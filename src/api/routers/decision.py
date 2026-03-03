from fastapi import APIRouter, Depends, HTTPException
from typing import Annotated, List, Optional
import uuid
from pydantic import BaseModel

from src.domain.models import (
    Possibility,
    DecisionDossier,
    PossibilityOrigin,
    Decision,
    SystemState,
    DecisionLevel,
    DecisionStatus,
    DecisionHorizon
)
from src.domain.config import ProviderConfig
from src.domain.policy_engine import PolicySignal, AlertLevel
from src.use_cases.decision_engine import DecisionIntelligenceEngine
from src.use_cases.application_service import AegisApplicationService
from src.api.dependencies import get_decision_engine, get_app_service

router = APIRouter(prefix="/decision", tags=["decision"])


# =========================
# REQUEST MODELS
# =========================

class EvaluateRequest(ProviderConfig):
    possibility: Possibility


class ProposePossibilityRequest(BaseModel):
    title: str
    description: str
    origin: PossibilityOrigin
    proposed_by: uuid.UUID


class ProposeDecisionRequest(BaseModel):
    """
    Mature contract:
    Frontend expresses intent only.
    Domain derives level, horizon and policies.
    """
    possibility_id: str
    decisor_id: uuid.UUID


class ExecuteDecisionRequest(BaseModel):
    decision_id: uuid.UUID
    executor_id: uuid.UUID


# =========================
# RESPONSE MODELS
# =========================

class PossibilityResponse(BaseModel):
    result: str
    possibility: Possibility
    policy_signals: List[PolicySignal]


class DecisionSummaryResponse(BaseModel):
    decision: Decision
    policy_signals: List[PolicySignal]
    result: Optional[str] = None


class DecisionResponse(BaseModel):
    result: str
    decision: Decision
    policy_signals: List[PolicySignal]
    dossier: Optional[DecisionDossier] = None


# =========================
# SYSTEM STATE
# =========================

@router.get("/system/mode", response_model=SystemState)
def get_system_mode(
    app_service: Annotated[AegisApplicationService, Depends(get_app_service)]
) -> SystemState:
    """
    Returns the current SystemState (NORMAL or SAFE_MODE).
    """
    decisors = app_service.repo.get_all_users()
    return app_service.governance.evaluate_system_mode(decisors)


# =========================
# POSSIBILITY
# =========================

@router.post("/possibility", response_model=PossibilityResponse)
def create_possibility(
    request: ProposePossibilityRequest,
    app_service: Annotated[AegisApplicationService, Depends(get_app_service)]
) -> PossibilityResponse:
    """
    Creates a formal Possibility Draft.
    SAFE_MODE may emit signals but does not block drafting.
    """
    possibility, signals = app_service.create_possibility(
        title=request.title,
        description=request.description,
        origin=request.origin,
        proposed_by=request.proposed_by
    )

    if any(s.level == AlertLevel.WARNING_RED for s in signals):
        result = "SAFE_MODE_ACTIVE"
    else:
        result = possibility.status.value

    return PossibilityResponse(
        result=result,
        possibility=possibility,
        policy_signals=signals
    )


@router.get("/", response_model=List[DecisionSummaryResponse])
def get_all_decisions(
    app_service: Annotated[AegisApplicationService, Depends(get_app_service)]
) -> List[DecisionSummaryResponse]:
    """
    Returns all decisions as summaries (no dossier) for high-performance Roadmap sync.
    """
    results = app_service.get_all_decision_summaries()
    return [
        DecisionSummaryResponse(
            decision=dec,
            policy_signals=signals,
            result=dec.status.value
        )
        for dec, signals in results
    ]


@router.get("/{decision_id}", response_model=DecisionResponse)
def get_decision(
    decision_id: uuid.UUID,
    app_service: Annotated[AegisApplicationService, Depends(get_app_service)]
) -> DecisionResponse:
    """
    Returns a single decision with full dossier and signal data.
    """
    try:
        dec, signals, dossier = app_service.get_decision_with_signals(decision_id)
        return DecisionResponse(
            result=dec.status.value,
            decision=dec,
            policy_signals=signals,
            dossier=dossier
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# =========================
# DECISION
# =========================

@router.post("/propose", response_model=DecisionResponse)
def propose_decision(
    request: ProposeDecisionRequest,
    app_service: Annotated[AegisApplicationService, Depends(get_app_service)]
) -> DecisionResponse:
    """
    Proposes a Decision from a Possibility.

    Architecture-mature behavior:
    - No level comes from the frontend
    - Domain derives DecisionLevel internally
    """
    decision, signals = app_service.propose_decision(
        possibility_id=request.possibility_id,
        decisor_id=request.decisor_id
    )

    return DecisionResponse(
        result=decision.status.value,
        decision=decision,
        policy_signals=signals
    )


@router.post("/execute", response_model=DecisionResponse)
def execute_decision(
    request: ExecuteDecisionRequest,
    app_service: Annotated[AegisApplicationService, Depends(get_app_service)]
) -> DecisionResponse:
    """
    Attempts to execute a Decision.
    Final execution semantics are enforced by the domain.
    """
    decision, signals = app_service.execute_decision(
        decision_id=request.decision_id,
        executor_id=request.executor_id
    )

    return DecisionResponse(
        result=decision.status.value,
        decision=decision,
        policy_signals=signals
    )


# =========================
# INTELLIGENCE / EVALUATION
# =========================

@router.post("/evaluate", response_model=DecisionResponse)
async def evaluate_possibility(
    request: EvaluateRequest,
    engine: Annotated[DecisionIntelligenceEngine, Depends(get_decision_engine)],
    app_service: Annotated[AegisApplicationService, Depends(get_app_service)]
) -> DecisionResponse:
    """
    Triggers the 5-agent adversarial debate.
    """
    try:
        dossier = await engine.evaluate_possibility(request.possibility, request)
        
        # PERSISTENCE: Create a formal decision record for this evaluation
        decision = Decision(
            title=f"Execute {request.possibility.title}",
            possibility_id=request.possibility.id,
            level=DecisionLevel.L1,
            horizon=DecisionHorizon.NOW,
            status=DecisionStatus.UNDER_REVIEW, # AI-driven review state
            decisor_id=uuid.UUID("00000000-0000-0000-0000-000000000000") # System ID
        )
        
        # Save decision and its evaluations
        app_service.repo.save_decision(decision)
        for eval_data in dossier.agent_evaluations:
            app_service.repo.save_agent_evaluation(decision.id, eval_data)
            
        return DecisionResponse(
            result="EVALUATED",
            decision=decision,
            dossier=dossier,
            policy_signals=[]
        )
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"CRITICAL EVALUATION FAILURE: {str(e)}\n{error_trace}")
        raise HTTPException(
            status_code=500,
            detail=f"Inference Engine Failure: {str(e)}"
        )