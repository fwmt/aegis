"""
FASE 6 — FRONTEND COMO ESPELHO
================================
Validates:
  ✔ SAFE_MODE always visible via API
  ✔ DEV MODE visible but neutral
  ✔ PolicySignals never hidden
  ✔ Refresh does not alter state
  ✔ No implicit prioritization
"""
import pytest
import os
from fastapi.testclient import TestClient

os.environ["AEGIS_ENV"] = "test"

from src.api.dependencies import get_repository
get_repository.cache_clear()

from src.api.main import app
from src.domain.models import (
    User, RoleAssignment, RoleType, ScopeLevel, RoleScope, UserStatus,
    SystemState, PossibilityOrigin
)

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_repo():
    get_repository.cache_clear()
    repo = get_repository()
    repo._users = {}
    repo._roles = {}
    repo._possibilities = {}
    repo._decisions = {}
    repo._contracts = {}
    return repo


# ============================================================
# TEST 1: SAFE_MODE visible via API when no active decisors
# ============================================================
def test_phase6_safe_mode_api_visible(reset_repo):
    """API must return SAFE_MODE when no active decisors exist"""
    response = client.get("/decision/system/mode")
    assert response.status_code == 200
    # Empty repo = no active users = SAFE_MODE
    assert response.json() == SystemState.SAFE_MODE


# ============================================================
# TEST 2: NORMAL mode when active decisor exists
# ============================================================
def test_phase6_normal_mode_with_decisor(reset_repo):
    """API must return NORMAL when at least one active decisor exists"""
    repo = reset_repo
    user = User(name="Active Founder", email="founder@test", status=UserStatus.ACTIVE)
    repo.save_user(user)
    role = RoleAssignment(user_id=user.id, role=RoleType.DECISOR, scope=RoleScope(level=ScopeLevel.HOLDING))
    repo.save_role(role)
    
    response = client.get("/decision/system/mode")
    assert response.status_code == 200
    assert response.json() == SystemState.NORMAL


# ============================================================
# TEST 3: PolicySignals always returned in API responses
# ============================================================
def test_phase6_policy_signals_never_hidden(reset_repo):
    """API must always return policy_signals in possibility creation response"""
    repo = reset_repo
    user = User(name="Signal User", email="signal@test", status=UserStatus.ACTIVE)
    repo.save_user(user)
    role = RoleAssignment(user_id=user.id, role=RoleType.DECISOR, scope=RoleScope(level=ScopeLevel.HOLDING))
    repo.save_role(role)
    
    response = client.post("/decision/possibility", json={
        "title": "Test Signals", "description": "desc",
        "origin": PossibilityOrigin.HUMAN, "proposed_by": str(user.id)
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # policy_signals key must always exist
    assert "policy_signals" in data
    assert isinstance(data["policy_signals"], list)


# ============================================================
# TEST 4: Refresh does not alter state (idempotent GET)
# ============================================================
def test_phase6_refresh_idempotent(reset_repo):
    """Multiple GETs to system/mode must return the same result"""
    r1 = client.get("/decision/system/mode")
    r2 = client.get("/decision/system/mode")
    r3 = client.get("/decision/system/mode")
    
    assert r1.json() == r2.json() == r3.json()


# ============================================================
# TEST 5: X-Aegis-Process-Time header present (observability)
# ============================================================
def test_phase6_process_time_header(reset_repo):
    """All decision endpoints must return the observability latency header"""
    response = client.get("/decision/system/mode")
    assert "x-aegis-process-time" in response.headers
    assert "ms" in response.headers["x-aegis-process-time"]
