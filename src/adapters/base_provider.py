import asyncio
import json
import logging
from typing import List, Optional
from src.core.interfaces import IAgentProvider
from src.domain.models import Possibility, AgentEvaluation
from src.domain.config import PromptRef

logger = logging.getLogger(__name__)

class BaseProvider(IAgentProvider):
    """
    Abstract Base for concrete Providers to handle common timeout and retries.
    Enforces the 'timeout curto' and 'retries limitados' constraints.
    """
    
    def __init__(self, name: str, timeout_seconds: float = 30.0, max_retries: int = 2):
        self._name = name
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    @property
    def name(self) -> str:
        return self._name

    async def evaluate(self, possibility, role: str, prompt_ref) -> AgentEvaluation:
        last_error = None
        for attempt in range(self.max_retries):
            try:
                # Enforce strict timeout wrapper around the provider's actual call
                raw_json = await asyncio.wait_for(
                    self._call_model_api(possibility, role, prompt_ref),
                    timeout=self.timeout_seconds
                )
                
                # Parse and validate the response against the Pydantic schema
                # Schema failure triggers immediately fallback via exception
                data_dict = json.loads(raw_json)
                evaluation = AgentEvaluation(**data_dict)
                return evaluation
                
            except asyncio.TimeoutError as e:
                logger.warning(f"[{self.name}] Timeout on attempt {attempt+1}")
                last_error = e
            except json.JSONDecodeError as e:
                logger.warning(f"[{self.name}] Invalid JSON schema on attempt {attempt+1}")
                last_error = e
            except Exception as e:
                logger.error(f"[{self.name}] API error on attempt {attempt+1}: {e}")
                logger.debug(f"[{self.name}] Payload that caused error - Role: {role}, Prompt: {prompt_ref}")
                last_error = e
                
        # If all retries fail, bubble up to the Registry for Fallback
        raise RuntimeError(f"[{self.name}] Provider failed after {self.max_retries} attempts. Last error: {last_error}")

    async def _call_model_api(self, possibility, role: str, prompt_ref) -> str:
        """
        To be implemented by the specific provider. Must return a JSON string.
        """
        raise NotImplementedError()

    async def synthesize(self, possibility, evaluations, prompt_ref) -> dict:
        """
        Default synthesis implementation.
        """
        return {
            "synthesis_summary": "Institutional debate concluded. Divergent agent views require human synthesis.",
            "tradeoffs_explicit": ["Speed versus structural integrity", "Innovation versus risk exposure"],
            "points_of_disagreement": ["Varying risk tolerance levels", "Life-cycle estimations discordance"]
        }
