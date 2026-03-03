import pytest
import asyncio
from unittest.mock import AsyncMock
from src.domain.models import Possibility, CapabilityTag, AgentEvaluation
from src.domain.config import ProviderConfig, PromptRef
from src.core.interfaces import IAgentProvider
from src.adapters.registry import ProviderRegistry

class MockProvider(IAgentProvider):
    def __init__(self, name: str, should_fail: bool = False, delay: float = 0.0):
        self._name = name
        self.should_fail = should_fail
        self.delay = delay
        self.call_count = 0

    @property
    def name(self) -> str:
        return self._name

    async def evaluate(self, possibility: Possibility, role: str, prompt_ref: PromptRef) -> AgentEvaluation:
        self.call_count += 1
        if self.delay > 0:
            await asyncio.sleep(self.delay)
            
        if self.should_fail:
            raise ValueError(f"Provider {self._name} failed (Schema Error simulate).")
            
        return AgentEvaluation(
            agent_role=role, score=90.0, reasoning=f"Evaluated by {self._name}",
            risk_exposure_score=1.0, expected_lifespan_months=12, confidence_level=0.9
        )

@pytest.fixture
def possibility():
    return Possibility(id="123e4567-e89b-12d3-a456-426614174000", title="T", description="D", origin="HUMAN", proposed_by="123e4567-e89b-12d3-a456-426614174001", capabilities=[CapabilityTag.C1])

@pytest.fixture
def prompt_ref():
    return PromptRef(system_prompt_id="sys_1", version="v1")

@pytest.mark.asyncio
async def test_registry_happy_path(possibility, prompt_ref):
    active = MockProvider("openai")
    registry = ProviderRegistry([active])
    
    config = ProviderConfig(active_provider="openai", prompt_ref=prompt_ref)
    
    result = await registry.evaluate(possibility, "Risk", config)
    
    assert result.reasoning == "Evaluated by openai"
    assert active.call_count == 1

@pytest.mark.asyncio
async def test_registry_fallback_on_failure(possibility, prompt_ref):
    active = MockProvider("openai", should_fail=True)
    fallback = MockProvider("local_stub")
    
    registry = ProviderRegistry([active, fallback])
    
    config = ProviderConfig(
        active_provider="openai", 
        fallback_providers=["local_stub"],
        prompt_ref=prompt_ref
    )
    
    result = await registry.evaluate(possibility, "Risk", config)
    
    assert result.reasoning == "Evaluated by local_stub"
    assert active.call_count == 1
    assert fallback.call_count == 1

@pytest.mark.asyncio
async def test_registry_fail_closed(possibility, prompt_ref):
    active = MockProvider("openai", should_fail=True)
    
    registry = ProviderRegistry([active])
    
    config = ProviderConfig(
        active_provider="openai", 
        fallback_providers=[], # No fallbacks
        prompt_ref=prompt_ref
    )
    
    with pytest.raises(RuntimeError, match="All configured providers failed"):
        await registry.evaluate(possibility, "Risk", config)

@pytest.mark.asyncio
async def test_registry_shadow_mode_execution(possibility, prompt_ref):
    active = MockProvider("openai", delay=0.1)
    shadow = MockProvider("gemini", delay=0.5) # slow shadow
    
    registry = ProviderRegistry([active, shadow])
    
    config = ProviderConfig(
        active_provider="openai", 
        shadow_providers=["gemini"],
        prompt_ref=prompt_ref
    )
    
    # We await the active response, but the shadow should complete silently
    # We will await a bit extra in the test just to assert the shadow was called
    result = await registry.evaluate(possibility, "Risk", config)
    
    assert result.reasoning == "Evaluated by openai"
    assert active.call_count == 1
    
    # Wait for the shadow task to complete in the background
    await asyncio.sleep(0.6) 
    assert shadow.call_count == 1
