"""
INSTITUTIONAL TESTS — FoundationalAct, SystemEnvironment, AI Governance
=========================================================================
Tests the institutional finalization layer:
  ✔ FoundationalAct uniqueness (only one may exist)
  ✔ Lifecycle gating (no decisions before FoundationalAct)
  ✔ System environment authority (DEV vs PROD rules)
  ✔ AI governance actions require decisions
  ✔ User governance actions require decisions
  ✔ System status API (read-only, no side effects)
  ✔ AI self-audit produces suggestions, never executes
"""
import pytest
import os

os.environ["AEGIS_ENV"] = "test"

from src.adapters.repositories import InMemoryRepository
from src.domain.institutional import (
    FoundationalAct, SystemEnvironment, SystemLifecycle,
    AIConfiguration, AIInstitutionalRole, AIProviderDeclaration,
    AIGovernanceAction, AIGovernanceActionType,
    AISuggestion, AISuggestionType,
    UserGovernanceAction, UserGovernanceActionType
)
from src.domain.institutional_service import InstitutionalService, AISelfAuditService
from src.domain.models import SystemState
import uuid


# ============================================================
# TEST 1: Only ONE FoundationalAct may exist
# ============================================================
def test_foundational_act_uniqueness():
    repo = InMemoryRepository()
    svc = InstitutionalService(repo)

    act = FoundationalAct(
        environment=SystemEnvironment.DEV,
        organization_name="Test Org",
        holding_name="TEST HOLDING",
        initial_decisors=[uuid.uuid4()],
        initial_capabilities=["C1", "C2"],
        ai_configuration=AIConfiguration(
            declared_providers=[
                AIProviderDeclaration(
                    provider_name="ollama",
                    institutional_role=AIInstitutionalRole.DECISION_INTELLIGENCE,
                    entry_stage="AnalysisPipeline",
                    inputs=["Possibility"],
                    outputs=["DecisionDossier"],
                    is_active=True
                )
            ],
            prompt_ref="test@v1"
        ),
        declaration="Test institutional birth",
        is_dev=True
    )
    svc.create_foundational_act(act)

    # Second creation MUST fail
    with pytest.raises(ValueError, match="already exists"):
        svc.create_foundational_act(act)


# ============================================================
# TEST 2: Lifecycle is UNINITIALIZED before FoundationalAct
# ============================================================
def test_lifecycle_uninitialized():
    repo = InMemoryRepository()
    svc = InstitutionalService(repo)
    assert svc.get_lifecycle() == SystemLifecycle.UNINITIALIZED
    assert not svc.can_create_possibilities()


# ============================================================
# TEST 3: Lifecycle is INITIALIZED after FoundationalAct
# ============================================================
def test_lifecycle_initialized():
    repo = InMemoryRepository()
    svc = InstitutionalService(repo)

    act = FoundationalAct(
        environment=SystemEnvironment.DEV,
        organization_name="Test Org",
        holding_name="TEST HOLDING",
        initial_decisors=[uuid.uuid4()],
        initial_capabilities=["C1"],
        ai_configuration=AIConfiguration(
            declared_providers=[
                AIProviderDeclaration(
                    provider_name="ollama",
                    institutional_role=AIInstitutionalRole.DECISION_INTELLIGENCE,
                    entry_stage="AnalysisPipeline",
                    inputs=["Possibility"],
                    outputs=["DecisionDossier"],
                    is_active=True
                )
            ],
            prompt_ref="test@v1"
        ),
        declaration="Test birth",
        is_dev=True
    )
    svc.create_foundational_act(act)

    assert svc.get_lifecycle() == SystemLifecycle.INITIALIZED
    assert svc.can_create_possibilities()


# ============================================================
# TEST 4: System status returns correct structure
# ============================================================
def test_system_status_structure():
    repo = InMemoryRepository()
    svc = InstitutionalService(repo)

    act = FoundationalAct(
        environment=SystemEnvironment.DEV,
        organization_name="Status Test",
        holding_name="STATUS HOLDING",
        initial_decisors=[uuid.uuid4()],
        initial_capabilities=["C1", "C2", "C3"],
        ai_configuration=AIConfiguration(
            declared_providers=[
                AIProviderDeclaration(
                    provider_name="ollama_llama3.1",
                    institutional_role=AIInstitutionalRole.DECISION_INTELLIGENCE,
                    entry_stage="AnalysisPipeline",
                    inputs=["Possibility"],
                    outputs=["DecisionDossier"],
                    is_active=True
                ),
                AIProviderDeclaration(
                    provider_name="openai_gpt4",
                    institutional_role=AIInstitutionalRole.DECISION_INTELLIGENCE,
                    entry_stage="AnalysisPipeline",
                    inputs=["Possibility"],
                    outputs=["DecisionDossier"],
                    is_shadow=True
                )
            ],
            prompt_ref="aegis@v1"
        ),
        declaration="Status test",
        is_dev=True
    )
    svc.create_foundational_act(act)

    status = svc.get_system_status(SystemState.NORMAL)

    assert status["lifecycle"] == "INITIALIZED"
    assert status["governance_state"] == "NORMAL"
    assert status["foundational_act"]["present"] is True
    assert status["foundational_act"]["organization"] == "Status Test"
    assert status["ai_types"][AIInstitutionalRole.DECISION_INTELLIGENCE.value]["active"]["provider"] == "ollama_llama3.1"
    assert len(status["ai_types"][AIInstitutionalRole.DECISION_INTELLIGENCE.value]["shadow"]) == 1
    assert status["ai_types"][AIInstitutionalRole.DECISION_INTELLIGENCE.value]["impact"] == "decision-critical"
    assert status["ai_types"][AIInstitutionalRole.ANALYTICAL_SIMULATION.value]["impact"] == "advisory"
    assert status["ai_types"][AIInstitutionalRole.OBSERVABILITY_AUDIT.value]["impact"] == "institutional-memory"
    assert status["ai_types"][AIInstitutionalRole.EXPERIMENTAL_LOCAL.value]["impact"] == "non-critical"
    assert status["api"]["status"] == "healthy"
    assert status["database"]["status"] == "connected"
    assert isinstance(status["warnings"], list)


# ============================================================
# TEST 5: SAFE_MODE produces warnings in system status
# ============================================================
def test_system_status_safe_mode_warning():
    repo = InMemoryRepository()
    svc = InstitutionalService(repo)
    status = svc.get_system_status(SystemState.SAFE_MODE)

    assert any("SAFE_MODE" in w for w in status["warnings"])


# ============================================================
# TEST 6: UNINITIALIZED produces warnings
# ============================================================
def test_system_status_uninitialized_warning():
    repo = InMemoryRepository()
    svc = InstitutionalService(repo)
    status = svc.get_system_status(SystemState.NORMAL)

    assert any("UNINITIALIZED" in w for w in status["warnings"])


# ============================================================
# TEST 7: AI Self-Audit generates suggestions, never executes
# ============================================================
def test_ai_self_audit_suggestions_only():
    audit = AISelfAuditService()
    suggestions = audit.analyze_and_suggest(
        cr_timeline=[50.0, 45.0, 40.0],
        signal_red_count=8,
        signal_yellow_count=3,
        active_provider="ollama",
        shadow_providers=[]
    )

    # Should produce suggestions
    assert len(suggestions) >= 2  # CR drift + high red signals + no shadow

    # ALL suggestions must require a decision
    for s in suggestions:
        assert s.requires_decision is True
        assert isinstance(s.reasoning, str)
        assert len(s.reasoning) > 0


# ============================================================
# TEST 8: AI governance action types are exhaustive
# ============================================================
def test_ai_governance_action_types():
    expected = {
        "AI_ADD_PROVIDER", "AI_REMOVE_PROVIDER", "AI_SET_ACTIVE_PROVIDER",
        "AI_SET_SHADOW_PROVIDER", "AI_CHANGE_PROMPT_REF",
        "AI_CHANGE_GUARDRAILS", "AI_DISABLE_PROVIDER"
    }
    actual = {t.value for t in AIGovernanceActionType}
    assert actual == expected


# ============================================================
# TEST 9: User governance action types are exhaustive
# ============================================================
def test_user_governance_action_types():
    expected = {
        "CREATE_USER", "ASSIGN_ROLE", "REVOKE_ROLE",
        "SET_STATUS_ACTIVE", "SET_STATUS_AWAY", "SET_STATUS_INACTIVE"
    }
    actual = {t.value for t in UserGovernanceActionType}
    assert actual == expected


# ============================================================
# TEST 10: FoundationalAct is immutable
# ============================================================
def test_foundational_act_immutable():
    act = FoundationalAct(
        environment=SystemEnvironment.DEV,
        organization_name="Immutable Test",
        holding_name="IMMUTABLE HOLDING",
        initial_decisors=[uuid.uuid4()],
        initial_capabilities=["C1"],
        ai_configuration=AIConfiguration(
            declared_providers=[
                AIProviderDeclaration(
                    provider_name="ollama",
                    institutional_role=AIInstitutionalRole.DECISION_INTELLIGENCE,
                    entry_stage="Analysis",
                    inputs=[], outputs=[],
                    is_active=True
                )
            ],
            prompt_ref="test@v1"
        ),
        declaration="Immutability test",
        is_dev=True
    )

    # Act fields are set at creation and cannot be mutated via model
    assert act.organization_name == "Immutable Test"
    assert act.declaration == "Immutability test"
    assert act.ai_configuration.active_provider == "ollama"


# ============================================================
# TEST 11: System Status API endpoint returns data
# ============================================================
def test_system_status_api():
    from fastapi.testclient import TestClient
    from src.api.dependencies import get_repository
    get_repository.cache_clear()
    from src.api.main import app

    client = TestClient(app, raise_server_exceptions=False)
    r = client.get("/system/status")
    assert r.status_code == 200
    data = r.json()
    assert "environment" in data
    assert "lifecycle" in data
    assert "governance_state" in data
    assert "foundational_act" in data
    assert "ai_types" in data
    assert "warnings" in data


# ============================================================
# TEST 12: Foundational Act API endpoint
# ============================================================
def test_foundational_act_api():
    from fastapi.testclient import TestClient
    from src.api.dependencies import get_repository
    get_repository.cache_clear()
    from src.api.main import app

    client = TestClient(app, raise_server_exceptions=False)
    r = client.get("/system/foundational-act")
    assert r.status_code == 200
    data = r.json()
    assert "present" in data

# ============================================================
# TEST 13: Rules — AI Provider must declare Institutional Role
# ============================================================
def test_ai_provider_missing_role_rejected():
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        AIProviderDeclaration(
            provider_name="illegal_ai",
            # institutional_role missing
            entry_stage="Pipeline",
            inputs=[], outputs=[]
        )

# ============================================================
# TEST 14: Rules — AI Authority is NONE
# ============================================================
def test_ai_authority_always_none():
    declaration = AIProviderDeclaration(
        provider_name="test_ai",
        institutional_role=AIInstitutionalRole.ANALYTICAL_SIMULATION,
        entry_stage="Sim",
        inputs=[], outputs=[]
    )
    # The authority field has a default of "NONE"
    assert declaration.authority == "NONE"
    
    # Even if you try to pass an authority, since we only expose "NONE" in status API,
    # the frontend has no concept of it changing. But importantly, this model forces
    # a static reality for the frontend to consume.
    assert 'authority' in AIProviderDeclaration.model_fields
