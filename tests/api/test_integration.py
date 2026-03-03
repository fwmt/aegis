import pytest
from fastapi.testclient import TestClient
import uuid
from datetime import datetime

from src.api.main import app
from src.domain.models import User, RoleAssignment, RoleType, ScopeLevel, RoleScope, DecisionLevel, PossibilityOrigin, SystemState, UserStatus

client = TestClient(app)

@pytest.fixture
def mock_db_with_active_decisor():
    """Seed the in-memory repository with an active founder decisor"""
    import os
    os.environ["AEGIS_ENV"] = "test"
    from src.api.dependencies import get_repository
    
    get_repository.cache_clear()
    repo = get_repository()
    
    # Clean state
    repo._users = {}
    repo._roles = {}
    repo._possibilities = {}
    repo._decisions = {}
    repo._contracts = {}

    founder = User(name="Test Founder", email="test@aegis.os")
    repo.save_user(founder)
    
    role = RoleAssignment(
        user_id=founder.id, role=RoleType.DECISOR, 
        scope=RoleScope(level=ScopeLevel.HOLDING)
    )
    repo.save_role(role)
    
    return repo, founder

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert "Aegis OS is running" in response.json()["status"]

def test_system_mode_normal(mock_db_with_active_decisor):
    response = client.get("/decision/system/mode")
    assert response.status_code == 200
    assert response.json() == SystemState.NORMAL

def test_system_mode_safe_mode(mock_db_with_active_decisor):
    repo, founder = mock_db_with_active_decisor
    # Removing active founder by changing status
    founder.status = UserStatus.INACTIVE
    repo.save_user(founder) # Must explicitly save to Postgres
    
    response = client.get("/decision/system/mode")
    assert response.status_code == 200
    assert response.json() == SystemState.SAFE_MODE

def test_create_possibility_blocked_by_safe_mode(mock_db_with_active_decisor):
    repo, founder = mock_db_with_active_decisor
    founder.status = UserStatus.INACTIVE # Induces SAFE_MODE
    repo.save_user(founder) # Must explicitly save to Postgres
    
    response = client.post("/decision/possibility", json={
        "title": "Buy Server",
        "description": "desc",
        "origin": PossibilityOrigin.HUMAN,
        "proposed_by": str(founder.id)
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["result"] == "SAFE_MODE_ACTIVE"
    
    signals = data["policy_signals"]
    assert len(signals) > 0
    assert signals[0]["policy_name"] == "SAFE_MODE_ACTIVE"
    assert signals[0]["level"] == "WARNING_RED"

def test_propose_decision_generates_advisory_signals(mock_db_with_active_decisor):
    repo, founder = mock_db_with_active_decisor
    
    # Need a possibility first
    possibility_res = client.post("/decision/possibility", json={
        "title": "Major L3 Risk",
        "description": "High impact",
        "origin": PossibilityOrigin.HUMAN,
        "proposed_by": str(founder.id)
    })
    
    assert possibility_res.status_code == 200
    possibility_id = possibility_res.json()["possibility"]["id"]
    
    # Propose it as L3
    decision_res = client.post("/decision/propose", json={
        "possibility_id": possibility_id,
        "level": DecisionLevel.L3,
        "decisor_id": str(founder.id)
    })
    
    assert decision_res.status_code == 200
    data = decision_res.json()
    
    # Domain validation passed, decision creates
    assert data["decision"]["level"] == DecisionLevel.L3
    
    # Extract explicitly conveyed PolicySignals
    signals = data["policy_signals"]
    assert len(signals) > 0
    
    # Check for the expected Warning about L3 with 0 capabilities and Solo Proposer
    policies = [s["policy_name"] for s in signals]
    assert "MissingCapabilitiesForLevel" in policies
    assert "SoloDecisionAtHighLevel" in policies
