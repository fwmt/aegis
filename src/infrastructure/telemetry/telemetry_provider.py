import hashlib
import json
import uuid
from datetime import datetime

from src.core.interfaces import IAgentProvider
from src.domain.models import Possibility, AgentEvaluation, AIInteractionLog
from src.domain.config import PromptRef
from src.adapters.postgres_repository import PostgresRepository

class TelemetryProviderWrapper(IAgentProvider):
    """
    Decorator pattern isolating Observability from the Domain.
    Wraps any concrete IAgentProvider (e.g. OllamaProvider, OpenAIProvider).
    Cryptographically hashes inputs/outputs and asynchronously persists 
    the AIInteractionLog without the DecisionIntelligenceEngine knowing.
    """
    
    def __init__(self, inner_provider: IAgentProvider, repository: PostgresRepository):
        self._inner = inner_provider
        self.repo = repository

    @property
    def name(self) -> str:
        # Transparent proxy
        return self._inner.name

    async def evaluate(self, possibility, role: str, prompt_ref) -> AgentEvaluation:
        # 1. Capture Input State
        input_payload = json.dumps({
            "possibility_id": str(possibility.id),
            "role": role,
            "prompt_version": prompt_ref.version
        }, sort_keys=True)
        
        input_hash = hashlib.sha256(input_payload.encode('utf-8')).hexdigest()
        
        # 2. Execute Inner Provider (Unmodified)
        evaluation = await self._inner.evaluate(possibility, role, prompt_ref)
        
        # 3. Capture Output State
        output_payload_raw = evaluation.model_dump_json()
        output_payload_sorted = json.dumps(json.loads(output_payload_raw), sort_keys=True)
        output_hash = hashlib.sha256(output_payload_sorted.encode('utf-8')).hexdigest()
        
        # 4. Generate Telemetry Log
        log = AIInteractionLog(
            id=uuid.uuid4(),
            capability_id=role, # Mapping role to capability context for the log
            prompt_ref=f"{prompt_ref.system_prompt_id}@{prompt_ref.version}",
            model_id=self._inner.name,
            input_hash=input_hash,
            output_hash=output_hash,
            created_at=datetime.utcnow()
        )
        
        # 5. Persist Non-Invasively
        # In a real heavy-load scenario, this might push to a queue (Kafka/Redis)
        # For Aegis OS structural compliance, saving directly to Postgres via the wrapper is sufficient
        self.repo.save_ai_log(log)
        
        return evaluation

    async def synthesize(self, possibility, evaluations, prompt_ref) -> dict:
        """
        Transparent proxy for synthesis.
        """
        return await self._inner.synthesize(possibility, evaluations, prompt_ref)
