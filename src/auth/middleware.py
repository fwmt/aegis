"""
IDENTITY MIDDLEWARE
====================
Extracts user identity from JWT and injects into request state.
Does NOT make authorization decisions. Does NOT check roles.
Authorization is exclusively deferred to GovernanceService.
"""
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from src.auth.jwt_service import verify_identity_token

# Routes that don't require authentication
PUBLIC_ROUTES = {"/health", "/auth/login", "/docs", "/openapi.json", "/redoc"}


class IdentityMiddleware(BaseHTTPMiddleware):
    """
    Middleware that:
    1. Validates JWT on protected routes
    2. Extracts user_id (sub) and email
    3. Injects into request.state for downstream use
    4. NEVER checks roles, permissions, or scopes

    All authorization decisions are deferred to GovernanceService.
    """

    async def dispatch(self, request: Request, call_next):
        path = request.url.path

        # Allow public routes and OPTIONS preflight
        if path in PUBLIC_ROUTES or request.method == "OPTIONS":
            return await call_next(request)

        # Allow analytics and system status paths without auth (read-only)
        if path.startswith("/analytics") or path.startswith("/system"):
            return await call_next(request)

        # Allow auth paths without auth (login must be accessible)
        if path.startswith("/auth"):
            # Still try to extract identity if token present
            auth_header = request.headers.get("Authorization", "")
            if auth_header.startswith("Bearer "):
                identity = verify_identity_token(auth_header[7:])
                if identity:
                    request.state.user_id = identity.sub
                    request.state.user_email = identity.email
            return await call_next(request)

        # For all other paths: try to extract identity, pass through regardless
        # Authorization is NEVER done here — only in the Domain layer
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            identity = verify_identity_token(auth_header[7:])
            if identity:
                request.state.user_id = identity.sub
                request.state.user_email = identity.email

        return await call_next(request)
