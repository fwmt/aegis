import json
from src.domain.models import Possibility
from src.domain.config import PromptRef
from src.adapters.base_provider import BaseProvider

class OpenAIProvider(BaseProvider):
    """
    OpenAI Adapter.
    In a real implementation, this would use `openai` SDK or `httpx` to POST /chat/completions.
    To adhere to the 'no external SDK in Core' and 'Mock external SDKs' rules, 
    we implement the interface signature exactly but mock the network call.
    """
    
    def __init__(self, api_key: str = "mocked"):
        super().__init__(name="openai", timeout_seconds=5.0, max_retries=2)
        self.api_key = api_key

    async def _call_model_api(self, possibility, role: str, prompt_ref) -> str:
        # Simulate network delay to OpenAI
        # MOCKED SDK BEHAVIOR for testability
        return json.dumps({
            "agent_role": role,
            "score": 88.0,
            "technical_justification": f"OpenAI ({prompt_ref.version}) evaluated possibility {possibility.id}",
            "risk_exposure_score": 4.0,
            "expected_lifespan_months": 24,
            "confidence_level": 0.9
        })

    async def synthesize(self, possibility, evaluations, prompt_ref) -> dict:
        return {
            "synthesis_summary": "OpenAI: Institutional debate concluded. Divergent agent views require human synthesis.",
            "tradeoffs_explicit": ["OpenAI: Speed versus structural integrity", "OpenAI: Innovation versus risk exposure"],
            "points_of_disagreement": ["OpenAI: Varying risk tolerance levels", "OpenAI: Life-cycle estimations discordance"]
        }
