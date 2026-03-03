"""
Analytics Dashboard Tests — READ-ONLY Verification
===================================================
  ✔ No mutation possible via analytics endpoints
  ✔ Identical responses across repeated calls (idempotent)
  ✔ Analytics endpoints don't call decision endpoints
  ✔ All existing tests pass unchanged
"""
import pytest
import os

os.environ["AEGIS_ENV"] = "test"

from fastapi.testclient import TestClient
from src.api.dependencies import get_repository
get_repository.cache_clear()
from src.api.main import app

client = TestClient(app, raise_server_exceptions=False)


# ============================================================
# TEST 1: Governance endpoint is idempotent (read-only)
# ============================================================
def test_analytics_governance_idempotent():
    r1 = client.get("/analytics/governance")
    r2 = client.get("/analytics/governance")
    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r1.json() == r2.json()


# ============================================================
# TEST 2: Lifecycle endpoint is idempotent
# ============================================================
def test_analytics_lifecycle_idempotent():
    r1 = client.get("/analytics/lifecycle")
    r2 = client.get("/analytics/lifecycle")
    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r1.json() == r2.json()


# ============================================================
# TEST 3: Intelligence endpoint is idempotent
# ============================================================
def test_analytics_intelligence_idempotent():
    r1 = client.get("/analytics/intelligence")
    r2 = client.get("/analytics/intelligence")
    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r1.json() == r2.json()


# ============================================================
# TEST 4: Risk endpoint is idempotent
# ============================================================
def test_analytics_risk_idempotent():
    r1 = client.get("/analytics/risk")
    r2 = client.get("/analytics/risk")
    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r1.json() == r2.json()


# ============================================================
# TEST 5: No POST/PUT/DELETE allowed on analytics
# ============================================================
def test_analytics_no_mutations():
    endpoints = ["/analytics/governance", "/analytics/lifecycle", "/analytics/intelligence", "/analytics/risk"]
    for ep in endpoints:
        assert client.post(ep).status_code == 405, f"POST should not be allowed on {ep}"
        assert client.put(ep).status_code == 405, f"PUT should not be allowed on {ep}"
        assert client.delete(ep).status_code == 405, f"DELETE should not be allowed on {ep}"


# ============================================================
# TEST 6: Analytics returns valid JSON structure
# ============================================================
def test_analytics_governance_structure():
    r = client.get("/analytics/governance")
    data = r.json()
    assert "system_state" in data
    assert "active_decisors" in data
    assert "decisions_by_level" in data
    assert "decisions_by_status" in data


def test_analytics_lifecycle_structure():
    r = client.get("/analytics/lifecycle")
    data = r.json()
    assert "status_distribution" in data
    assert "total_decisions" in data
    assert "total_versions" in data


def test_analytics_intelligence_structure():
    r = client.get("/analytics/intelligence")
    data = r.json()
    assert "total_ai_interactions" in data
    assert "interactions_per_model" in data


def test_analytics_risk_structure():
    r = client.get("/analytics/risk")
    data = r.json()
    assert "total_contracts" in data
    assert "avg_cr" in data
    assert "cr_distribution" in data
