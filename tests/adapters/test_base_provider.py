import pytest
import asyncio
import json
from src.domain.models import Possibility, CapabilityTag
from src.domain.config import PromptRef
from src.adapters.mock_providers import LocalModelProvider, MockSDKProvider

@pytest.fixture
def possibility():
    return Possibility(id="123e4567-e89b-12d3-a456-426614174000", title="T", description="D", origin="HUMAN", proposed_by="123e4567-e89b-12d3-a456-426614174001", capabilities=[CapabilityTag.C2])

@pytest.fixture
def prompt_ref():
    return PromptRef(system_prompt_id="sys_1", version="v1")

@pytest.mark.asyncio
async def test_base_provider_schema_failure_fallback(possibility, prompt_ref):
    # This mock returns invalid JSON, triggering the schema failure & retries limit
    bad_provider = MockSDKProvider(name="bad_json", return_text="{ invalid json }")
    
    with pytest.raises(RuntimeError, match="Provider failed after"):
        await bad_provider.evaluate(possibility, role="Risk", prompt_ref=prompt_ref)

@pytest.mark.asyncio
async def test_base_provider_timeout(possibility, prompt_ref):
    # This mock delays for 3s, but timeout is 2s on MockSDKProvider
    slow_provider = MockSDKProvider(name="slow", return_text='{}', delay=3.0)
    
    with pytest.raises(RuntimeError, match="Provider failed after"):
        await slow_provider.evaluate(possibility, role="Risk", prompt_ref=prompt_ref)

@pytest.mark.asyncio
async def test_local_stub_deterministic_behavior(possibility, prompt_ref):
    local = LocalModelProvider(name="local", deterministic_response={
        "agent_role": "stub",
        "score": 99.0,
        "reasoning": "Local works!",
        "risk_exposure_score": 0.5,
        "expected_lifespan_months": 120,
        "confidence_level": 1.0
    })
    
    result = await local.evaluate(possibility, role="Proponent", prompt_ref=prompt_ref)
    assert result.agent_role == "Proponent"
    assert result.score == 99.0
    assert result.reasoning == "Local works!"
