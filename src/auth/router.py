"""
AUTH ROUTER — DEV-ONLY LOGIN
==============================
Provides a simple email/password login endpoint for DEV mode.
Issues identity-only JWTs. No RBAC, no role claims.
"""
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uuid

from src.auth.jwt_service import issue_identity_token, verify_identity_token

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: str
    password: str


class LoginResponse(BaseModel):
    token: str
    user_id: str
    email: str


# DEV user registry — matches seeder.py
DEV_USERS = {
    "founder@aegis.os": {
        "id": uuid.UUID("550e8400-e29b-41d4-a716-446655440000"),
        "name": "Mock Founder",
        "password": "aegis2025"
    }
}


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest):
    """DEV-only login. Issues identity-only JWT. NO roles, NO permissions."""
    user = DEV_USERS.get(payload.email)
    if not user or payload.password != user["password"]:
        return JSONResponse(
            status_code=401,
            content={"message": "Authentication Failed", "details": "Invalid email or password"}
        )

    token = issue_identity_token(user["id"], payload.email)
    return LoginResponse(token=token, user_id=str(user["id"]), email=payload.email)


@router.get("/identity")
def get_current_identity(request: Request):
    """Returns identity from the JWT. No roles, no permissions."""
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return JSONResponse(status_code=401, content={"message": "Not authenticated"})

    identity = verify_identity_token(auth_header[7:])
    if not identity:
        return JSONResponse(status_code=401, content={"message": "Invalid token"})

    return {"user_id": identity.sub, "email": identity.email}
