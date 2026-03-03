import json
import asyncio
from src.domain.models import Possibility
from src.domain.config import PromptRef
from src.adapters.base_provider import BaseProvider

class LocalModelProvider(BaseProvider):
    """
    Deterministic stub for fallback and testing.
    Since it is local, it never fails due to network, ensuring fail-closed safety.
    """
    
    def __init__(self, name: str = "local_stub", deterministic_response: dict = None):
        super().__init__(name=name, timeout_seconds=1.0)
        self.deterministic_response = deterministic_response or {
            "agent_role": "stub",
            "score": 50.0,
            "reasoning": "Fallback local stub evaluation",
            "risk_exposure_score": 5.0,
            "expected_lifespan_months": 12,
            "confidence_level": 0.5
        }

    async def _call_model_api(self, possibility, role: str, prompt_ref) -> str:
        # Simulate local compute delay
        await asyncio.sleep(0.01)
        
        resp = self.deterministic_response.copy()
        resp["agent_role"] = role
        return json.dumps(resp)

class MockSDKProvider(BaseProvider):
    """
    A generic adapter that simulates an SDK response for tests,
    capable of returning malformed JSON to trigger schema errors.
    """
    def __init__(self, name: str, return_text: str, delay: float = 0.0):
        super().__init__(name=name, timeout_seconds=2.0, max_retries=1)
        self.return_text = return_text
        self.delay = delay
        
    async def _call_model_api(self, possibility, role: str, prompt_ref) -> str:
        await asyncio.sleep(self.delay)
        return self.return_text
