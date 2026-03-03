import pytest
import httpx
from unittest.mock import patch, MagicMock
from src.domain.models import Possibility, CapabilityTag
from src.domain.config import PromptRef
from src.adapters.ollama_provider import OllamaProvider

@pytest.fixture
def possibility():
    return Possibility(id="123e4567-e89b-12d3-a456-426614174000", title="T", description="D", origin="HUMAN", proposed_by="123e4567-e89b-12d3-a456-426614174001", capabilities=[CapabilityTag.C1])

@pytest.fixture
def prompt_ref():
    return PromptRef(system_prompt_id="sys_L1", version="v1.0")

@pytest.mark.asyncio
async def test_ollama_provider_success(possibility, prompt_ref):
    provider = OllamaProvider(base_url="http://mock:11434", model_name="llama3")
    
    # Mock the HTTP response from Ollama using a MagicMock (synchronous methods)
    mock_response = MagicMock()
    mock_response.status_code = 200
    # Simulate a perfectly shaped JSON string returning from the model
    valid_json_response = '{"agent_role": "Risk", "score": 85.0, "reasoning": "Local evaluation", "risk_exposure_score": 3.0, "expected_lifespan_months": 24, "confidence_level": 0.9}'
    mock_response.json.return_value = {"response": valid_json_response}
    
    with patch("httpx.AsyncClient.post", return_value=mock_response) as mock_post:
        result = await provider.evaluate(possibility, "Risk", prompt_ref)
        
        assert provider.name == "ollama"
        assert result.agent_role == "Risk"
        assert result.score == 85.0
        assert result.reasoning == "Local evaluation"
        
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        assert "http://mock:11434/api/generate" in args[0]
        assert kwargs["json"]["model"] == "llama3"
        assert kwargs["json"]["format"] == "json"
