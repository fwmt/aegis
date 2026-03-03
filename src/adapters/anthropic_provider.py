import json
from src.domain.models import Possibility
from src.domain.config import PromptRef
from src.adapters.base_provider import BaseProvider

class AnthropicProvider(BaseProvider):
    """
    Anthropic Adapter (Claude).
    """
    
    def __init__(self, api_key: str = "mocked"):
        super().__init__(name="anthropic", timeout_seconds=5.0, max_retries=2)
        self.api_key = api_key

    async def _call_model_api(self, possibility, role: str, prompt_ref) -> str:
        return json.dumps({
            "agent_role": role,
            "score": 82.0,
            "technical_justification": f"Anthropic ({prompt_ref.version}) evaluated possibility {possibility.id}",
            "risk_exposure_score": 3.0,
            "expected_lifespan_months": 36,
            "confidence_level": 0.85
        })

    async def synthesize(self, possibility, evaluations, prompt_ref) -> dict:
        return {
            "synthesis_summary": "Anthropic: Institutional debate concluded. Divergent agent views require human synthesis.",
            "tradeoffs_explicit": ["Anthropic: Speed versus structural integrity", "Anthropic: Innovation versus risk exposure"],
            "points_of_disagreement": ["Anthropic: Varying risk tolerance levels", "Anthropic: Life-cycle estimations discordance"]
        }
