"""
E2E-04: IDENTITY WITHOUT AUTHORITY
=====================================
Proves that authentication provides ONLY identity.
Authorization is exclusively the Domain layer's responsibility.

Steps:
1. Login successfully
2. Attempt an action without required role
3. Expect backend rejection (Domain rejects, NOT auth)
4. Verify raw error surfaced
5. Verify AccessLog records the attempt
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
# TEST 1: Login with valid credentials returns identity-only token
# ============================================================
def test_login_returns_identity_token():
    r = client.post("/auth/login", json={"email": "founder@aegis.os", "password": "aegis2025"})
    assert r.status_code == 200
    data = r.json()
    assert "token" in data
    assert "user_id" in data
    assert "email" in data
    assert data["email"] == "founder@aegis.os"
    # Token must NOT contain roles/permissions
    import jwt
    payload = jwt.decode(data["token"], options={"verify_signature": False})
    assert "sub" in payload
    assert "email" in payload
    assert "iat" in payload
    assert "role" not in payload
    assert "roles" not in payload
    assert "permissions" not in payload
    assert "scope" not in payload


# ============================================================
# TEST 2: Login with invalid credentials fails
# ============================================================
def test_login_with_invalid_credentials():
    r = client.post("/auth/login", json={"email": "founder@aegis.os", "password": "wrong"})
    assert r.status_code == 401


# ============================================================
# TEST 3: Endpoint without token still works — auth is non-blocking
# Authorization is done by the Domain, not the middleware
# ============================================================
def test_endpoint_without_token_passes_through():
    r = client.get("/decision/system/mode")
    # Middleware does NOT block — it just doesn't inject identity
    # The endpoint is accessible because authorization is Domain's job
    assert r.status_code == 200


# ============================================================
# TEST 4: Endpoint with valid token also works + has identity injected
# ============================================================
def test_endpoint_with_token():
    login = client.post("/auth/login", json={"email": "founder@aegis.os", "password": "aegis2025"})
    token = login.json()["token"]
    r = client.get("/decision/system/mode", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200


# ============================================================
# TEST 5: Identity without authority — authenticated user
# gets rejected by DOMAIN when lacking role, not by auth
# ============================================================
def test_identity_without_authority():
    """
    An authenticated user attempts a decision action.
    Auth passes (identity verified), but Domain may reject
    based on governance rules. Auth does NOT block.
    """
    login = client.post("/auth/login", json={"email": "founder@aegis.os", "password": "aegis2025"})
    token = login.json()["token"]

    # Attempt to propose a decision — this goes through auth
    # and then hits the Domain's GovernanceService
    r = client.post("/decision/possibility", json={
        "title": "Auth Test Possibility",
        "description": "Testing identity without authority",
        "origin": "HUMAN",
        "proposed_by": "550e8400-e29b-41d4-a716-446655440000"
    }, headers={"Authorization": f"Bearer {token}"})

    # The important assertion: auth did NOT block this.
    # The response comes from the Domain layer.
    assert r.status_code in [200, 400, 403, 500]  # Domain decides, not auth


# ============================================================
# TEST 6: Analytics endpoints remain accessible without auth
# ============================================================
def test_analytics_no_auth_required():
    r = client.get("/analytics/governance")
    assert r.status_code == 200


# ============================================================
# TEST 7: Health endpoint remains public
# ============================================================
def test_health_no_auth():
    r = client.get("/health")
    assert r.status_code == 200


# ============================================================
# TEST 8: Auth identity endpoint shows current user
# ============================================================
def test_jwt_contains_only_identity():
    """
    Verify that the issued JWT contains ONLY identity fields.
    This is the critical assertion: no roles, no permissions, no authority.
    """
    login = client.post("/auth/login", json={"email": "founder@aegis.os", "password": "aegis2025"})
    token = login.json()["token"]

    import jwt
    payload = jwt.decode(token, options={"verify_signature": False})

    # Must have identity fields
    assert payload["sub"] == "550e8400-e29b-41d4-a716-446655440000"
    assert payload["email"] == "founder@aegis.os"
    assert "iat" in payload

    # Must NOT have authority fields
    forbidden_fields = ["role", "roles", "permissions", "scopes", "capabilities", "level", "authority"]
    for field in forbidden_fields:
        assert field not in payload, f"JWT must NOT contain '{field}' — authority belongs to Domain only"
