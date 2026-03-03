import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, desc

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, desc

from src.domain.models import (
    User, RoleAssignment, Possibility, Decision, DecisionContract,
    Event, Incident, AccessLog, AIInteractionLog, AgentEvaluation
)
from src.adapters.orm import (
    DBUser, DBRoleAssignment, DBPossibility, DBDecision, DBDecisionContract,
    DBEvent, DBIncident, DBAccessLog, DBAIInteractionLog, DBAgentEvaluation
)

class PostgresRepository:
    """
    Adapter layer for Postgres persistence.
    Enforces IMMUTABILITY and APPEND-ONLY constraints natively via SQL.
    - Revisions are new rows (INSERT).
    - Queries always fetch the latest surrogate_id.
    - NO SQL UPDATE statements allowed.
    """
    _foundational_act = None  # Process-level singleton for FoundationalAct
    
    def __init__(self, session_factory):
        # We accept a session factory (e.g. sessionmaker) to yield sessions per transaction
        self.session_factory = session_factory

    # --- USERS ---
    def get_user(self, user_id: uuid.UUID) -> Optional[User]:
        with self.session_factory() as session:
            db_user = session.execute(
                select(DBUser).where(DBUser.id == user_id).order_by(desc(DBUser.surrogate_id)).limit(1)
            ).scalar_one_or_none()
            
            if not db_user:
                return None
            
            return User(
                id=db_user.id, name=db_user.name, email=db_user.email,
                status=db_user.status, created_at=db_user.created_at
            )

    def save_user(self, user: User) -> None:
        with self.session_factory() as session:
            # STRICT RULE: Always INSERT, never UPDATE
            new_row = DBUser(
                id=user.id, name=user.name, email=user.email,
                status=user.status, created_at=user.created_at
            )
            session.add(new_row)
            session.commit()

    def get_all_users(self) -> List[User]:
        # Requires a distinct query on surrogate to get the latest state for ALL users
        # For simplicity in this demo, we can just grab latest per distinct ID (Postgres DISTINCT ON)
        with self.session_factory() as session:
            # Postgres specific: DISTINCT ON
            query = select(DBUser).distinct(DBUser.id).order_by(DBUser.id, desc(DBUser.surrogate_id))
            db_users = session.execute(query).scalars().all()
            
            return [
                User(id=u.id, name=u.name, email=u.email, status=u.status, created_at=u.created_at)
                for u in db_users
            ]

    # --- ROLES ---
    def get_user_roles(self, user_id: uuid.UUID) -> List[RoleAssignment]:
        from src.domain.models import RoleScope
        with self.session_factory() as session:
            # Get latest state of each active role assignment
            query = select(DBRoleAssignment).where(
                DBRoleAssignment.user_id == user_id
            ).distinct(DBRoleAssignment.id).order_by(DBRoleAssignment.id, desc(DBRoleAssignment.surrogate_id))
            
            db_roles = session.execute(query).scalars().all()
            return [
                RoleAssignment(
                    id=r.id, user_id=r.user_id, role=r.role,
                    scope=RoleScope(level=r.scope_level, company_id=r.scope_company_id, capability=r.scope_capability),
                    valid_from=r.valid_from, valid_until=r.valid_until
                )
                for r in db_roles
            ]

    def save_role(self, role: RoleAssignment) -> None:
        with self.session_factory() as session:
            new_row = DBRoleAssignment(
                id=role.id, user_id=role.user_id, role=role.role,
                scope_level=role.scope.level, scope_company_id=role.scope.company_id,
                scope_capability=role.scope.capability,
                valid_from=role.valid_from, valid_until=role.valid_until
            )
            session.add(new_row)
            session.commit()

    # --- POSSIBILITIES ---
    def get_possibility(self, possibility_id: uuid.UUID) -> Optional[Possibility]:
        with self.session_factory() as session:
            db_poss = session.execute(
                select(DBPossibility).where(DBPossibility.id == possibility_id).order_by(desc(DBPossibility.surrogate_id)).limit(1)
            ).scalar_one_or_none()
            
            if not db_poss:
                return None
                
            return Possibility(
                id=db_poss.id, title=db_poss.title, description=db_poss.description,
                origin=db_poss.origin, proposed_by=db_poss.proposed_by,
                capabilities=db_poss.capabilities, status=db_poss.status,
                created_at=db_poss.created_at
            )

    def save_possibility(self, possibility: Possibility) -> None:
        with self.session_factory() as session:
            new_row = DBPossibility(
                id=possibility.id, title=possibility.title, description=possibility.description,
                origin=possibility.origin, proposed_by=possibility.proposed_by,
                capabilities=[c.value for c in possibility.capabilities], 
                status=possibility.status, created_at=possibility.created_at
            )
            session.add(new_row)
            session.commit()

    # --- DECISIONS ---
    def get_decision(self, decision_id: uuid.UUID) -> Optional[Decision]:
        with self.session_factory() as session:
            db_dec = session.execute(
                select(DBDecision).where(DBDecision.id == decision_id).order_by(desc(DBDecision.surrogate_id)).limit(1)
            ).scalar_one_or_none()
            
            if not db_dec:
                return None
                
            return Decision(
                id=db_dec.id, title=db_dec.title, possibility_id=db_dec.possibility_id,
                level=db_dec.level, horizon=db_dec.horizon, status=db_dec.status,
                decisor_id=db_dec.decisor_id, created_at=db_dec.created_at
            )

    def save_decision(self, decision: Decision) -> None:
        with self.session_factory() as session:
            new_row = DBDecision(
                id=decision.id, title=decision.title, possibility_id=decision.possibility_id,
                level=decision.level, horizon=decision.horizon, status=decision.status,
                decisor_id=decision.decisor_id, created_at=decision.created_at
            )
            session.add(new_row)
            session.commit()

    def get_all_decisions(self) -> List[Decision]:
        with self.session_factory() as session:
            # Postgres specific: DISTINCT ON to get ONLY the latest version of each decision
            query = select(DBDecision).distinct(DBDecision.id).order_by(DBDecision.id, desc(DBDecision.surrogate_id))
            db_decs = session.execute(query).scalars().all()
            
            return [
                Decision(
                    id=d.id, title=d.title, possibility_id=d.possibility_id,
                    level=d.level, horizon=d.horizon, status=d.status,
                    decisor_id=d.decisor_id, created_at=d.created_at
                )
                for d in db_decs
            ]

    # --- CONTRACTS ---
    def get_contract(self, contract_id: uuid.UUID) -> Optional[DecisionContract]:
        with self.session_factory() as session:
            db_contract = session.execute(
                select(DBDecisionContract).where(DBDecisionContract.id == contract_id).order_by(desc(DBDecisionContract.surrogate_id)).limit(1)
            ).scalar_one_or_none()
            
            if not db_contract:
                return None
                
            return DecisionContract(
                id=db_contract.id, decision_id=db_contract.decision_id,
                intention=db_contract.intention, scope_included=db_contract.scope_included,
                scope_excluded=db_contract.scope_excluded, accepted_risks=db_contract.accepted_risks,
                success_criteria=db_contract.success_criteria, review_clause=db_contract.review_clause,
                cr_proposed=db_contract.cr_proposed, cr_accepted=db_contract.cr_accepted,
                human_justification=db_contract.human_justification, created_at=db_contract.created_at
            )

    def save_contract(self, contract: DecisionContract) -> None:
        from sqlalchemy.exc import IntegrityError
        with self.session_factory() as session:
            new_row = DBDecisionContract(
                id=contract.id, decision_id=contract.decision_id,
                intention=contract.intention, scope_included=contract.scope_included,
                scope_excluded=contract.scope_excluded, accepted_risks=contract.accepted_risks,
                success_criteria=contract.success_criteria, review_clause=contract.review_clause,
                cr_proposed=contract.cr_proposed, cr_accepted=contract.cr_accepted,
                human_justification=contract.human_justification, created_at=contract.created_at
            )
            session.add(new_row)
            try:
                session.commit()
            except IntegrityError as e:
                session.rollback()
                raise ValueError(f"Contract appending violation. Decision {contract.decision_id} already has a contract. Create a new revision/object instead.") from e

    # --- OBSERVABILITY / TELEMETRY ---
    def save_access_log(self, log: AccessLog) -> None:
        with self.session_factory() as session:
            new_row = DBAccessLog(
                id=log.id, user_id=log.user_id, resource_type=log.resource_type,
                resource_id=log.resource_id, action=log.action, timestamp=log.timestamp
            )
            session.add(new_row)
            session.commit()

    def save_ai_log(self, log: AIInteractionLog) -> None:
        with self.session_factory() as session:
            new_row = DBAIInteractionLog(
                id=log.id, capability_id=log.capability_id, prompt_ref=log.prompt_ref,
                model_id=log.model_id, input_hash=log.input_hash, output_hash=log.output_hash,
                created_at=log.created_at
            )
            session.add(new_row)
            session.commit()

    # --- FOUNDATIONAL ACT ---
    def get_foundational_act(self):
        return PostgresRepository._foundational_act

    def save_foundational_act(self, act) -> None:
        if PostgresRepository._foundational_act is not None:
            raise ValueError("FoundationalAct already exists. Append-only violation.")
        PostgresRepository._foundational_act = act

    def save_agent_evaluation(self, decision_id: uuid.UUID, evaluation: AgentEvaluation) -> None:
        with self.session_factory() as session:
            new_row = DBAgentEvaluation(
                decision_id=decision_id,
                agent_role=evaluation.agent_role,
                technical_justification=evaluation.technical_justification,
                score=evaluation.score,
                risk_exposure_score=evaluation.risk_exposure_score,
                confidence_level=evaluation.confidence_level,
                expected_lifespan_months=evaluation.expected_lifespan_months
            )
            session.add(new_row)
            session.commit()

    def get_agent_evaluations(self, decision_id: uuid.UUID) -> List[AgentEvaluation]:
        with self.session_factory() as session:
            query = select(DBAgentEvaluation).where(
                DBAgentEvaluation.decision_id == decision_id
            ).order_by(DBAgentEvaluation.surrogate_id)
            
            db_evals = session.execute(query).scalars().all()
            return [
                AgentEvaluation(
                    agent_role=e.agent_role,
                    technical_justification=e.technical_justification,
                    score=e.score,
                    risk_exposure_score=e.risk_exposure_score,
                    confidence_level=e.confidence_level,
                    expected_lifespan_months=e.expected_lifespan_months
                )
                for e in db_evals
            ]
