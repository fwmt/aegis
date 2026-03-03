"""
INSTITUTIONAL LAYER — Foundational Act, System Environment, AI Governance
==========================================================================
New institutional models that sit ALONGSIDE existing Domain entities.
The existing models.py is NOT modified. These extend the institutional surface.
All models are Pydantic, immutable, append-only.
"""
from typing import List, Optional, Dict
from datetime import datetime
from pydantic import BaseModel, Field
import uuid
from enum import Enum


# ============================================================
# SYSTEM ENVIRONMENT AUTHORITY
# ============================================================

class SystemEnvironment(str, Enum):
    DEV = "DEV"
    PROD = "PROD"


class SystemLifecycle(str, Enum):
    UNINITIALIZED = "UNINITIALIZED"
    INITIALIZED = "INITIALIZED"


# ============================================================
# FOUNDATIONAL ACT — Institutional Birth
# ============================================================

class AIInstitutionalRole(str, Enum):
    DECISION_INTELLIGENCE = "DECISION_INTELLIGENCE"
    ANALYTICAL_SIMULATION = "ANALYTICAL_SIMULATION"
    OBSERVABILITY_AUDIT = "OBSERVABILITY_AUDIT"
    EXPERIMENTAL_LOCAL = "EXPERIMENTAL_LOCAL"


class AIProviderDeclaration(BaseModel):
    """
    Explicit declaration of an AI provider's institutional role and jurisdiction.
    AI is an instrument, not an actor. Authority is ALWAYS NONE.
    """
    provider_name: str
    institutional_role: AIInstitutionalRole
    entry_stage: str
    inputs: List[str]
    outputs: List[str]
    authority: str = "NONE"
    is_active: bool = False
    is_shadow: bool = False


class AIConfiguration(BaseModel):
    """Initial AI provider configuration at system birth."""
    declared_providers: List[AIProviderDeclaration] = Field(default_factory=list)
    prompt_ref: str
    guardrails: List[str] = Field(default_factory=list)

    @property
    def active_provider(self) -> Optional[str]:
        for p in self.declared_providers:
            if p.is_active and p.institutional_role == AIInstitutionalRole.DECISION_INTELLIGENCE:
                return p.provider_name
        return None

    @property
    def shadow_providers(self) -> List[str]:
        return [p.provider_name for p in self.declared_providers if p.is_shadow and p.institutional_role == AIInstitutionalRole.DECISION_INTELLIGENCE]


class FoundationalAct(BaseModel):
    """
    The single, immutable act that creates the institution.
    Only ONE may exist. Must precede any Possibility or Decision.
    """
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    environment: SystemEnvironment
    organization_name: str
    holding_name: str
    initial_decisors: List[uuid.UUID]
    initial_capabilities: List[str]
    ai_configuration: AIConfiguration
    declaration: str  # Institutional intent
    is_dev: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ============================================================
# AI INSTITUTIONAL GOVERNANCE ACTIONS
# ============================================================

class AIGovernanceActionType(str, Enum):
    AI_ADD_PROVIDER = "AI_ADD_PROVIDER"
    AI_REMOVE_PROVIDER = "AI_REMOVE_PROVIDER"
    AI_SET_ACTIVE_PROVIDER = "AI_SET_ACTIVE_PROVIDER"
    AI_SET_SHADOW_PROVIDER = "AI_SET_SHADOW_PROVIDER"
    AI_CHANGE_PROMPT_REF = "AI_CHANGE_PROMPT_REF"
    AI_CHANGE_GUARDRAILS = "AI_CHANGE_GUARDRAILS"
    AI_DISABLE_PROVIDER = "AI_DISABLE_PROVIDER"


class AIGovernanceAction(BaseModel):
    """
    An AI governance action that must go through
    Possibility → Decision → DecisionContract.
    """
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    action_type: AIGovernanceActionType
    target_provider: Optional[str] = None
    parameters: Dict[str, str] = Field(default_factory=dict)
    decision_id: Optional[uuid.UUID] = None  # Linked to governing decision
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ============================================================
# AI SELF-AUDIT — ADVISORY ONLY
# ============================================================

class AISuggestionType(str, Enum):
    SWITCH_PROVIDER = "SWITCH_PROVIDER"
    ADD_SHADOW = "ADD_SHADOW"
    REMOVE_SHADOW = "REMOVE_SHADOW"
    UPDATE_GUARDRAILS = "UPDATE_GUARDRAILS"
    UPDATE_PROMPT_REF = "UPDATE_PROMPT_REF"
    INVESTIGATE_DRIFT = "INVESTIGATE_DRIFT"


class AISuggestion(BaseModel):
    """
    AI-generated advisory suggestion. NEVER executed automatically.
    Requires explicit human decision via Possibility → Decision flow.
    """
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    suggestion_type: AISuggestionType
    reasoning: str
    data: Dict[str, str] = Field(default_factory=dict)
    requires_decision: bool = True  # Always True — suggestions only
    acknowledged: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ============================================================
# USER/ROLE GOVERNANCE ACTION TYPES
# ============================================================

class UserGovernanceActionType(str, Enum):
    CREATE_USER = "CREATE_USER"
    ASSIGN_ROLE = "ASSIGN_ROLE"
    REVOKE_ROLE = "REVOKE_ROLE"
    SET_STATUS_ACTIVE = "SET_STATUS_ACTIVE"
    SET_STATUS_AWAY = "SET_STATUS_AWAY"
    SET_STATUS_INACTIVE = "SET_STATUS_INACTIVE"


class UserGovernanceAction(BaseModel):
    """
    User/role changes that are ONLY possible via institutional decisions.
    No CRUD endpoints, no UI shortcuts.
    """
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    action_type: UserGovernanceActionType
    target_user_id: Optional[uuid.UUID] = None
    parameters: Dict[str, str] = Field(default_factory=dict)
    decision_id: Optional[uuid.UUID] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
