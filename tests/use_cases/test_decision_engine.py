import pytest
from unittest.mock import AsyncMock, patch
from src.domain.models import (
    Possibility,
    CapabilityTag,
    AgentEvaluation,
    PossibilityStatus
)
from src.use_cases.decision_engine import DecisionIntelligenceEngine
from src.core.interfaces import IAgentProvider
from src.domain.config import ProviderConfig, PromptRef

class MockAgentProvider(IAgentProvider):
    @property
    def name(self) -> str:
        return "mock"

    async def evaluate(self, possibility: Possibility, role: str, prompt_ref, active_provider=None, shadow_providers=None, fallback_providers=None) -> AgentEvaluation:
        # Mocking responses based on the agent role
        if role == "Proponent":
            return AgentEvaluation(
                agent_role=role, score=90.0, technical_justification="Pros", 
                risk_exposure_score=2.0, expected_lifespan_months=60, confidence_level=0.9
            )
        elif role == "Counter-arguer":
            return AgentEvaluation(
                agent_role=role, score=40.0, technical_justification="Cons", 
                risk_exposure_score=8.0, expected_lifespan_months=12, confidence_level=0.8
            )
        elif role == "Risk & Exposure":
            return AgentEvaluation(
                agent_role=role, score=60.0, technical_justification="Risk assessment", 
                risk_exposure_score=6.0, expected_lifespan_months=36, confidence_level=0.85
            )
        elif role == "Strategic Alignment":
            return AgentEvaluation(
                agent_role=role, score=85.0, technical_justification="Strategic fit", 
                risk_exposure_score=3.0, expected_lifespan_months=48, confidence_level=0.95
            )
        elif role == "Obsolescence":
            return AgentEvaluation(
                agent_role=role, score=70.0, technical_justification="Obsolescence projection", 
                risk_exposure_score=5.0, expected_lifespan_months=24, confidence_level=0.9
            )
        raise ValueError(f"Unknown role {role}")

    async def synthesize(self, possibility, evaluations, prompt_ref) -> dict:
        return {
            "synthesis_summary": "Mock: Institutional debate concluded.",
            "tradeoffs_explicit": ["Mock Tradeoff"],
            "points_of_disagreement": ["Mock Discord"]
        }

import uuid
from src.domain.models import PossibilityOrigin

@pytest.fixture
def possibility():
    return Possibility(
        id=uuid.UUID("123e4567-e89b-12d3-a456-426614174000"),
        title="Test Possibility",
        description="Testing the engine",
        origin=PossibilityOrigin.HUMAN,
        proposed_by=uuid.UUID("123e4567-e89b-12d3-a456-426614174001"),
        capabilities=[CapabilityTag.C1]
    )

@pytest.mark.asyncio
async def test_decision_engine_generates_dossier(possibility):
    provider = MockAgentProvider()
    engine = DecisionIntelligenceEngine(provider)
    
    config = ProviderConfig(
        active_provider="mock",
        shadow_providers=[],
        fallback_providers=[],
        prompt_ref=PromptRef(system_prompt_id="test_sys", version="v1.0")
    )
    
    dossier = await engine.evaluate_possibility(possibility, config)
    
    assert dossier.possibility_id == possibility.id
    assert len(dossier.agent_evaluations) == 5
    assert dossier.tradeoffs_explicit is not None
    assert dossier.proposed_retained_capability > 0
    assert possibility.status == PossibilityStatus.PROMOTED
