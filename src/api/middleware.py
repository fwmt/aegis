import time
import uuid
from datetime import datetime
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from src.domain.models import AccessLog, ActionType

class ObservabilityMiddleware(BaseHTTPMiddleware):
    """
    Non-Invasive API Access Log capture.
    It intercepts all requests to Aegis OS interfaces, measures execution time,
    and dispatches the event via FastAPI BackgroundTasks (or inherently async flow)
    to prevent latency penalties on the core domain execution.
    """

    async def dispatch(self, request: Request, call_next) -> Response:
        start_time = time.perf_counter()
        
        # 1. Capture inner execution
        response = await call_next(request)
        
        process_time = time.perf_counter() - start_time
        
        # We only log structural Domain events implicitly (e.g. /decision, /possibility)
        path = request.url.path
        if path.startswith("/decision") or path.startswith("/possibility"):
            action = ActionType.WRITE if request.method in ["POST", "PUT", "DELETE"] else ActionType.READ
            if response.status_code >= 400:
                action = ActionType.DENIED
                
            # Naive User extraction, in production this comes from JWT headers
            # For Aegis OS dev, we mock a system context ID or read headers if attached
            user_id = request.headers.get("X-Aegis-User-ID")
            if not user_id:
                # Fallback to system actor ID if undefined for pure metrics
                user_id = "00000000-0000-0000-0000-000000000000"
                
            # Log Generation
            log = AccessLog(
                id=uuid.uuid4(),
                user_id=uuid.UUID(user_id),
                resource_type=path.split("/")[1] if len(path) > 1 else "API",
                resource_id=path,
                action=action,
                timestamp=datetime.utcnow()
            )
            
            # Non-invasive background extraction
            # In a true high throughput environment, dispatch to Kafka here.
            # We'll push it to a simple custom background dispatcher using the app state
            if hasattr(request.app.state, "repository"):
                request.app.state.repository.save_access_log(log)
            
            # 2. Attach Telemetry Headers invisibly
            response.headers["X-Aegis-Process-Time"] = str(round(process_time * 1000, 2)) + "ms"
            
        return response
