import json
from src.domain.models import Possibility
from src.domain.config import PromptRef
from src.adapters.base_provider import BaseProvider

class GeminiProvider(BaseProvider):
    """
    Google Gemini Adapter.
    """
    
    def __init__(self, api_key: str = "mocked"):
        super().__init__(name="gemini", timeout_seconds=5.0, max_retries=2)
        self.api_key = api_key

    async def _call_model_api(self, possibility, role: str, prompt_ref) -> str:
        return json.dumps({
            "agent_role": role,
            "score": 90.0,
            "technical_justification": f"Gemini ({prompt_ref.version}) evaluated possibility {possibility.id}",
            "risk_exposure_score": 5.0,
            "expected_lifespan_months": 48,
            "confidence_level": 0.95
        })

    async def synthesize(self, possibility, evaluations, prompt_ref) -> dict:
        return {
            "synthesis_summary": "Gemini: Institutional debate concluded. Divergent agent views require human synthesis.",
            "tradeoffs_explicit": ["Gemini: Speed versus structural integrity", "Gemini: Innovation versus risk exposure"],
            "points_of_disagreement": ["Gemini: Varying risk tolerance levels", "Gemini: Life-cycle estimations discordance"]
        }
