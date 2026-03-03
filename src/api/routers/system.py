"""
SYSTEM STATUS ROUTER — Read-Only Institutional Awareness
========================================================
Exposes:
  /system/status           — Full system status report
  /system/foundational-act — FoundationalAct (read-only)
  /system/ai/suggestions   — AI self-audit suggestions (read-only)

No side effects. No mutations. No authority.
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, List, Dict

router = APIRouter(prefix="/system", tags=["system"])


# ============================================================
# Typed Substructures (Explicit Institutional Contracts)
# ============================================================

class DatabaseStatus(BaseModel):
    connected: bool
    engine: str


class APIStatus(BaseModel):
    version: str
    uptime: str


class AIStatus(BaseModel):
    active_provider: str
    shadow_providers: List[str]


class ObservabilityStatus(BaseModel):
    logging: bool
    metrics: bool
    tracing: bool


# ============================================================
# Pydantic Response Models
# ============================================================

class FoundationalActResponse(BaseModel):
    present: bool
    id: Optional[str] = None
    environment: Optional[str] = None
    organization_name: Optional[str] = None
    holding_name: Optional[str] = None
    initial_decisors: Optional[List[str]] = None
    initial_capabilities: Optional[List[str]] = None
    ai_active: Optional[str] = None
    ai_shadow: Optional[List[str]] = None
    declaration: Optional[str] = None
    is_dev: Optional[bool] = None
    created_at: Optional[str] = None


class SystemStatusResponse(BaseModel):
    environment: str
    lifecycle: str
    governance_state: str
    foundational_act: FoundationalActResponse
    database: DatabaseStatus
    api: APIStatus
    ai: AIStatus
    observability: ObservabilityStatus
    warnings: List[str]


class AISuggestionResponse(BaseModel):
    id: str
    suggestion_type: str
    technical_rationale: str
    data: Dict[str, str]
    requires_decision: bool


# ============================================================
# Endpoints
# ============================================================

@router.get("/status", response_model=SystemStatusResponse)
def get_system_status():
    """Read-only system status. No side effects."""
    from src.api.dependencies import get_repository, get_governance_service
    from src.domain.institutional_service import InstitutionalService

    repo = get_repository()
    gov = get_governance_service()
    inst = InstitutionalService(repo)

    all_users = repo.get_all_users()
    gov_state = gov.evaluate_system_mode(all_users)

    status = inst.get_system_status(gov_state)
    return SystemStatusResponse(**status)


@router.get("/foundational-act", response_model=FoundationalActResponse)
def get_foundational_act():
    """Read-only FoundationalAct. No mutations."""
    from src.api.dependencies import get_repository
    from src.domain.institutional_service import InstitutionalService

    repo = get_repository()
    inst = InstitutionalService(repo)
    act = inst.get_foundational_act()

    if act is None:
        return FoundationalActResponse(present=False)

    return FoundationalActResponse(
        present=True,
        id=str(act.id),
        environment=act.environment.value,
        organization_name=act.organization_name,
        holding_name=act.holding_name,
        initial_decisors=[str(d) for d in act.initial_decisors],
        initial_capabilities=act.initial_capabilities,
        ai_active=act.ai_configuration.active_provider,
        ai_shadow=act.ai_configuration.shadow_providers,
        declaration=act.declaration,
        is_dev=act.is_dev,
        created_at=act.created_at.isoformat()
    )


@router.get("/ai/suggestions", response_model=List[AISuggestionResponse])
def get_ai_suggestions():
    """AI self-audit suggestions. Advisory only. Never executes."""
    from src.api.dependencies import get_repository
    from src.domain.institutional_service import InstitutionalService, AISelfAuditService

    repo = get_repository()
    inst = InstitutionalService(repo)
    act = inst.get_foundational_act()

    if not act:
        return []

    audit = AISelfAuditService()
    suggestions = audit.analyze_and_suggest(
        cr_timeline=[],
        signal_red_count=0,
        signal_yellow_count=0,
        active_provider=act.ai_configuration.active_provider,
        shadow_providers=act.ai_configuration.shadow_providers
    )

    return [
        AISuggestionResponse(
            id=str(s.id),
            suggestion_type=s.suggestion_type.value,
            technical_rationale=s.reasoning,
            data=s.data,
            requires_decision=s.requires_decision
        )
        for s in suggestions
    ]