from sqlalchemy import Column, String, Float, DateTime, Enum as SAEnum, ForeignKey, JSON, Integer, Text, UniqueConstraint
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
import uuid
from datetime import datetime

from src.domain.models import (
    UserStatus, RoleType, ScopeLevel, PossibilityOrigin, PossibilityStatus,
    DecisionLevel, DecisionHorizon, DecisionStatus, ConflictType,
    EventType, IncidentSeverity, IncidentCategory, IncidentStatus, ActionType
)

Base = declarative_base()

class DBUser(Base):
    __tablename__ = "users"
    
    # Immutability pattern: Surrogate ID for appending, UUID for domain identity
    surrogate_id = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(PG_UUID(as_uuid=True), index=True, nullable=False)
    
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    status = Column(SAEnum(UserStatus), nullable=False, default=UserStatus.ACTIVE)
    created_at = Column(DateTime, default=datetime.utcnow)

class DBRoleAssignment(Base):
    __tablename__ = "role_assignments"
    
    surrogate_id = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(PG_UUID(as_uuid=True), index=True, nullable=False)
    
    user_id = Column(PG_UUID(as_uuid=True), nullable=False)
    role = Column(SAEnum(RoleType), nullable=False)
    
    # Scope representation
    scope_level = Column(SAEnum(ScopeLevel), nullable=False)
    scope_company_id = Column(PG_UUID(as_uuid=True), nullable=True)
    scope_capability = Column(String, nullable=True)
    
    valid_from = Column(DateTime, default=datetime.utcnow)
    valid_until = Column(DateTime, nullable=True)

class DBPossibility(Base):
    __tablename__ = "possibilities"
    
    surrogate_id = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(PG_UUID(as_uuid=True), index=True, nullable=False)
    
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    origin = Column(SAEnum(PossibilityOrigin), nullable=False)
    proposed_by = Column(PG_UUID(as_uuid=True), nullable=False)
    capabilities = Column(JSON, default=list)  # List of capability tags
    status = Column(SAEnum(PossibilityStatus), nullable=False, default=PossibilityStatus.DRAFT)
    created_at = Column(DateTime, default=datetime.utcnow)

class DBDecision(Base):
    __tablename__ = "decisions"
    
    surrogate_id = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(PG_UUID(as_uuid=True), index=True, nullable=False)
    
    title = Column(String, nullable=False)
    possibility_id = Column(PG_UUID(as_uuid=True), nullable=False)
    level = Column(SAEnum(DecisionLevel), nullable=False)
    horizon = Column(SAEnum(DecisionHorizon), nullable=False)
    status = Column(SAEnum(DecisionStatus), nullable=False, default=DecisionStatus.PENDING)
    decisor_id = Column(PG_UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class DBDecisionContract(Base):
    __tablename__ = "decision_contracts"
    
    surrogate_id = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(PG_UUID(as_uuid=True), index=True, nullable=False)
    
    decision_id = Column(PG_UUID(as_uuid=True), nullable=False)
    intention = Column(Text, nullable=False)
    scope_included = Column(Text, nullable=False)
    scope_excluded = Column(Text, nullable=False)
    accepted_risks = Column(JSON, default=list)
    success_criteria = Column(JSON, default=list)
    review_clause = Column(Text, nullable=False)
    cr_proposed = Column(Float, nullable=False)
    cr_accepted = Column(Float, nullable=False)
    human_justification = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

class DBEvent(Base):
    __tablename__ = "events"
    
    surrogate_id = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(PG_UUID(as_uuid=True), index=True, nullable=False)
    
    related_decision_id = Column(PG_UUID(as_uuid=True), nullable=True)
    type = Column(SAEnum(EventType), nullable=False)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class DBIncident(Base):
    __tablename__ = "incidents"
    
    surrogate_id = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(PG_UUID(as_uuid=True), index=True, nullable=False)
    
    severity = Column(SAEnum(IncidentSeverity), nullable=False)
    category = Column(SAEnum(IncidentCategory), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(SAEnum(IncidentStatus), nullable=False, default=IncidentStatus.OPEN)
    created_at = Column(DateTime, default=datetime.utcnow)

class DBAccessLog(Base):
    __tablename__ = "access_logs"
    
    surrogate_id = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(PG_UUID(as_uuid=True), index=True, nullable=False)
    
    user_id = Column(PG_UUID(as_uuid=True), nullable=False, index=True)
    resource_type = Column(String, nullable=False)
    resource_id = Column(String, nullable=False)
    action = Column(SAEnum(ActionType), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

class DBAIInteractionLog(Base):
    __tablename__ = "ai_interaction_logs"
    
    surrogate_id = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(PG_UUID(as_uuid=True), index=True, nullable=False)
    
    capability_id = Column(String, nullable=False)
    prompt_ref = Column(String, nullable=False)
    model_id = Column(String, nullable=False)
    input_hash = Column(String, nullable=False)
    output_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

class DBAgentEvaluation(Base):
    __tablename__ = "agent_evaluations"
    
    surrogate_id = Column(Integer, primary_key=True, autoincrement=True)
    decision_id = Column(PG_UUID(as_uuid=True), index=True, nullable=False)
    
    agent_role = Column(String, nullable=False)
    technical_justification = Column(Text, nullable=False)
    score = Column(Integer, nullable=False)
    risk_exposure_score = Column(Integer, nullable=False)
    confidence_level = Column(Float, nullable=False)
    
    # Metadata for institutional tracking
    expected_lifespan_months = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
