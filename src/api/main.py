import uuid
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import logging
from contextlib import asynccontextmanager

from src.api.routers import decision
from src.api.routers import analytics
from src.api.routers import system as system_router
from src.auth.router import router as auth_router
from src.auth.middleware import IdentityMiddleware
from src.domain.exceptions import (
    UnauthorizedRoleError, ImmutableDecisionError,
    InvalidStatusTransitionError, AICapabilityViolationError, ScaleBlockedError
)
from src.api.middleware import ObservabilityMiddleware
from src.api.dependencies import get_repository

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Attach the repository to the app state for background telemetry
    from src.api.dependencies import get_repository, get_provider_registry
    app.state.repository = get_repository()
    
    # AI Lifecycle: Explicit Warmup to eliminate cold start on hardware (RTX 5070 Ti)
    # This loads the qwen3:30b model into VRAM before the first request.
    registry = get_provider_registry()
    for provider_name, provider in registry.providers.items():
        # Handle the TelemetryProviderWrapper to find the original adapter
        target = provider
        if hasattr(target, "inner"):
            target = getattr(target, "inner")
            
        if hasattr(target, "warmup"):
            logger.info(f"System: Priming AI Engine [{provider_name}]...")
            await target.warmup()

    yield
    # Shutdown: Close persistent HTTP pools to avoid leaking file descriptors
    logger.info("System: Shutting down AI Provider connections...")
    await registry.close()


def create_app() -> FastAPI:
    app = FastAPI(
        title="Aegis OS API",
        description="Decision Intelligence Engine & Capability Management API",
        version="1.0.0",
        lifespan=lifespan
    )

    app.include_router(decision.router)
    app.include_router(analytics.router)
    app.include_router(auth_router)
    app.include_router(system_router.router)

    from fastapi.middleware.cors import CORSMiddleware
    
    app.add_middleware(ObservabilityMiddleware)
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Identity middleware — extracts user_id from JWT, never checks roles
    app.add_middleware(IdentityMiddleware)

    # Domain Exceptions mappings
    @app.exception_handler(UnauthorizedRoleError)
    async def unauthorized_handler(request: Request, exc: UnauthorizedRoleError):
        return JSONResponse(status_code=403, content={"message": "Forbidden", "details": str(exc)})
        
    @app.exception_handler(ScaleBlockedError)
    async def scale_blocked_handler(request: Request, exc: ScaleBlockedError):
        return JSONResponse(status_code=423, content={"message": "Scale Blocked", "details": str(exc)})
        
    @app.exception_handler(ImmutableDecisionError)
    @app.exception_handler(InvalidStatusTransitionError)
    @app.exception_handler(AICapabilityViolationError)
    async def bad_request_handler(request: Request, exc: Exception):
        return JSONResponse(status_code=400, content={"message": "Domain Rule Violation", "details": str(exc)})

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        import traceback
        error_trace = traceback.format_exc()
        logger.error(f"Unhandled error: {exc}\n{error_trace}")
        return JSONResponse(
            status_code=500,
            content={
                "message": "Internal Server Error", 
                "details": f"{str(exc)} \n\n {error_trace}" if str(exc) else error_trace
            }
        )

    @app.get("/health")
    def health_check():
        return {"status": "Aegis OS is running (Anti-fragile)"}

    return app

app = create_app()
