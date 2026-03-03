"""
IDENTITY-ONLY JWT SERVICE
===========================
Issues tokens that answer ONLY: "Who is the human acting?"
Token contains: sub (user UUID), email, iat
Token does NOT contain: roles, scopes, permissions, capabilities.
"""
import jwt
import uuid
from datetime import datetime, timedelta
from dataclasses import dataclass
from typing import Optional

# DEV-only secret. In production, this would come from env/vault.
JWT_SECRET = "aegis-dev-identity-only-secret-do-not-use-in-prod"
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_HOURS = 24


@dataclass
class IdentityClaim:
    """
    Identity-only claim. No roles, no permissions, no authority.
    Authorization is exclusively the Domain layer's responsibility.
    """
    sub: str        # User UUID
    email: str      # Human email
    iat: float      # Issued-at timestamp


def issue_identity_token(user_id: uuid.UUID, email: str) -> str:
    """Issue a JWT containing ONLY identity fields. Zero authority."""
    now = datetime.utcnow()
    payload = {
        "sub": str(user_id),
        "email": email,
        "iat": now.timestamp(),
        "exp": (now + timedelta(hours=JWT_EXPIRY_HOURS)).timestamp(),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def verify_identity_token(token: str) -> Optional[IdentityClaim]:
    """Verify and decode a JWT. Returns identity claim or None."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return IdentityClaim(
            sub=payload["sub"],
            email=payload["email"],
            iat=payload["iat"]
        )
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError, KeyError):
        return None
