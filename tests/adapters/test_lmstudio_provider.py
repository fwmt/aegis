import pytest
import json
from unittest.mock import AsyncMock, MagicMock
from src.adapters.lmstudio_provider import LMStudioProvider
from src.domain.config import PromptRef
from src.domain.models import Possibility, PossibilityOrigin, CapabilityTag
import uuid

@pytest.fixture
def possibility():
    return Possibility(
        id=uuid.uuid4(),
        title="Test Expansion",
        description="Expand to new markets",
        origin=PossibilityOrigin.HUMAN,
        proposed_by=uuid.uuid4(),
        capabilities=[CapabilityTag.C1]
    )

@pytest.mark.asyncio
async def test_lmstudio_provider_parsing(possibility):
    provider = LMStudioProvider(base_url="http://mock-lmstudio:1234/v1")
    
    # Mock the internal httpx client
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [
            {
                "message": {
                    "content": json.dumps({
                        "agent_role": "Risk & Exposure",
                        "technical_justification": "Analysis indicates minimal surface area exposure.",
                        "score": 85.0,
                        "risk_exposure_score": 2.5,
                        "expected_lifespan_months": 24,
                        "confidence_level": 0.9
                    })
                }
            }
        ]
    }
    
    provider.client.post = AsyncMock(return_value=mock_response)
    
    prompt_ref = PromptRef(system_prompt_id="test", version="1.0")
    evaluation = await provider.evaluate(possibility, "Risk & Exposure", prompt_ref)
    
    assert evaluation.agent_role == "Risk & Exposure"
    assert evaluation.score == 85.0
    assert evaluation.risk_exposure_score == 2.5
    assert evaluation.confidence_level == 0.9
    assert "minimal surface area" in evaluation.technical_justification

@pytest.mark.asyncio
async def test_lmstudio_provider_synthesis(possibility):
    provider = LMStudioProvider(base_url="http://mock-lmstudio:1234/v1")
    
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [
            {
                "message": {
                    "content": json.dumps({
                        "synthesis_summary": "Debate concluded: favorable path.",
                        "tradeoffs_explicit": ["Speed vs Cost"],
                        "points_of_disagreement": ["Timeline"]
                    })
                }
            }
        ]
    }
    
    provider.client.post = AsyncMock(return_value=mock_response)
    
    prompt_ref = PromptRef(system_prompt_id="test", version="1.0")
    synthesis = await provider.synthesize(possibility, [], prompt_ref)
    
    assert synthesis["synthesis_summary"] == "Debate concluded: favorable path."
    assert "Speed vs Cost" in synthesis["tradeoffs_explicit"]
