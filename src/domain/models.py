from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field, field_validator
import uuid
from enum import Enum

# --- ENUMS ---

class UserStatus(str, Enum):
    ACTIVE = "ACTIVE"
    AWAY = "AWAY"
    INACTIVE = "INACTIVE"

class RoleType(str, Enum):
    PROPOSER = "PROPOSER"
    REVIEWER = "REVIEWER"
    DECISOR = "DECISOR"
    EXECUTOR = "EXECUTOR"
    GUARDIAN = "GUARDIAN"

class ScopeLevel(str, Enum):
    HOLDING = "HOLDING"
    COMPANY = "COMPANY"

class CapabilityTag(str, Enum):
    C1 = "C1"
    C2 = "C2"
    C3 = "C3"
    C4 = "C4"
    C5 = "C5"
    C6 = "C6"
    C7 = "C7"

class PossibilityOrigin(str, Enum):
    HUMAN = "HUMAN"
    AI = "AI"

class PossibilityStatus(str, Enum):
    DRAFT = "DRAFT"
    ANALYZING = "ANALYZING"
    DISCARDED = "DISCARDED"
    PROMOTED = "PROMOTED"

class DecisionLevel(str, Enum):
    L1 = "L1"
    L2 = "L2"
    L3 = "L3"

class DecisionHorizon(str, Enum):
    NOW = "NOW"
    NEXT = "NEXT"
    LATER = "LATER"

class DecisionStatus(str, Enum):
    PENDING = "PENDING"
    WAITING = "WAITING"
    EXECUTED = "EXECUTED"
    KILLED = "KILLED"
    UNDER_REVIEW = "UNDER_REVIEW"

class ConflictType(str, Enum):
    MUTUALLY_EXCLUSIVE = "MUTUALLY_EXCLUSIVE"
    RESOURCE_CONFLICT = "RESOURCE_CONFLICT"

class EventType(str, Enum):
    OPERATIONAL_DEVIATION = "OPERATIONAL_DEVIATION"
    SECURITY_INCIDENT = "SECURITY_INCIDENT"
    HUMAN_EVENT = "HUMAN_EVENT"
    CONFLICT_DETECTED = "CONFLICT_DETECTED"

class IncidentSeverity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class IncidentCategory(str, Enum):
    SECURITY = "SECURITY"
    ETHICS = "ETHICS"
    OPERATIONAL = "OPERATIONAL"

class IncidentStatus(str, Enum):
    OPEN = "OPEN"
    CONTAINED = "CONTAINED"
    CLOSED = "CLOSED"

class ActionType(str, Enum):
    READ = "READ"
    WRITE = "WRITE"
    DENIED = "DENIED"

class SystemState(str, Enum):
    NORMAL = "NORMAL"
    SAFE_MODE = "SAFE_MODE"

# --- VALUE OBJECTS ---

class RoleScope(BaseModel):
    level: ScopeLevel
    company_id: Optional[uuid.UUID] = None
    capability: Optional[CapabilityTag] = None

# --- ENTITIES ---

class User(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    name: str
    email: str
    status: UserStatus = UserStatus.ACTIVE
    created_at: datetime = Field(default_factory=datetime.utcnow)

class RoleAssignment(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    user_id: uuid.UUID
    role: RoleType
    scope: RoleScope
    valid_from: datetime = Field(default_factory=datetime.utcnow)
    valid_until: Optional[datetime] = None

class Possibility(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    title: str
    description: str
    origin: PossibilityOrigin
    proposed_by: uuid.UUID
    capabilities: List[CapabilityTag] = Field(default_factory=list)
    status: PossibilityStatus = PossibilityStatus.DRAFT
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Decision(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    title: str
    possibility_id: uuid.UUID
    level: DecisionLevel
    horizon: DecisionHorizon
    status: DecisionStatus = DecisionStatus.PENDING
    decisor_id: uuid.UUID
    created_at: datetime = Field(default_factory=datetime.utcnow)

class DecisionContract(BaseModel):
    # Immutable entity, append-only in DB. Revisions create new objects.
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    decision_id: uuid.UUID
    intention: str
    scope_included: str
    scope_excluded: str
    accepted_risks: List[str] = Field(default_factory=list)
    success_criteria: List[str] = Field(default_factory=list)
    review_clause: str
    cr_proposed: float
    cr_accepted: float
    human_justification: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class DecisionResponsibility(BaseModel):
    decision_id: uuid.UUID
    proposer_ids: List[uuid.UUID] = Field(default_factory=list)
    reviewer_ids: List[uuid.UUID] = Field(default_factory=list)
    executor_ids: List[uuid.UUID] = Field(default_factory=list)
    guardian_ids: List[uuid.UUID] = Field(default_factory=list)

class DecisionConflict(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    decision_ids: List[uuid.UUID]
    type: ConflictType
    detected_at: datetime = Field(default_factory=datetime.utcnow)

class Event(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    related_decision_id: Optional[uuid.UUID] = None
    type: EventType
    description: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Incident(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    severity: IncidentSeverity
    category: IncidentCategory
    description: str
    status: IncidentStatus = IncidentStatus.OPEN
    created_at: datetime = Field(default_factory=datetime.utcnow)

class AIInteractionLog(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    capability_id: str
    prompt_ref: str
    model_id: str
    input_hash: str
    output_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class AccessLog(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    user_id: uuid.UUID
    resource_type: str
    resource_id: str # Can be UUID string or generic identifier
    action: ActionType
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class AgentEvaluation(BaseModel):
    agent_role: str
    score: float = Field(ge=0.0, le=100.0)
    technical_justification: str
    risk_exposure_score: float = Field(ge=0.0, le=10.0)
    expected_lifespan_months: Optional[int] = None
    confidence_level: float = Field(ge=0.0, le=1.0)

class DecisionDossier(BaseModel):
    possibility_id: uuid.UUID
    agent_evaluations: List[AgentEvaluation]
    tradeoffs_explicit: List[str]
    points_of_disagreement: List[str]
    synthesis_summary: str
    proposed_retained_capability: float = Field(ge=0.0, le=100.0)
    
    # --- New explicit institutional fields ---
    decision_posture: Optional[str] = None
    blocking_reason: Optional[str] = None
    next_required_action: Optional[str] = None
    synthesis: Optional[dict] = None

