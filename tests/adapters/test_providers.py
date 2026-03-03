import pytest
from src.domain.models import Possibility, CapabilityTag
from src.domain.config import PromptRef
from src.adapters.openai_provider import OpenAIProvider
from src.adapters.anthropic_provider import AnthropicProvider
from src.adapters.gemini_provider import GeminiProvider

@pytest.fixture
def possibility():
    return Possibility(id="123e4567-e89b-12d3-a456-426614174000", title="T", description="D", origin="HUMAN", proposed_by="123e4567-e89b-12d3-a456-426614174001", capabilities=[CapabilityTag.C1])

@pytest.fixture
def prompt_ref():
    return PromptRef(system_prompt_id="sys_1", version="v1")

@pytest.mark.asyncio
async def test_openai_provider_success(possibility, prompt_ref):
    provider = OpenAIProvider()
    result = await provider.evaluate(possibility, "Risk", prompt_ref)
    
    assert provider.name == "openai"
    assert result.agent_role == "Risk"
    assert result.score == 88.0
    assert result.risk_exposure_score == 4.0

@pytest.mark.asyncio
async def test_anthropic_provider_success(possibility, prompt_ref):
    provider = AnthropicProvider()
    result = await provider.evaluate(possibility, "Proponent", prompt_ref)
    
    assert provider.name == "anthropic"
    assert result.agent_role == "Proponent"
    assert result.score == 82.0
    assert result.expected_lifespan_months == 36

@pytest.mark.asyncio
async def test_gemini_provider_success(possibility, prompt_ref):
    provider = GeminiProvider()
    result = await provider.evaluate(possibility, "Counter-arguer", prompt_ref)
    
    assert provider.name == "gemini"
    assert result.agent_role == "Counter-arguer"
    assert result.score == 90.0
    assert result.confidence_level == 0.95
