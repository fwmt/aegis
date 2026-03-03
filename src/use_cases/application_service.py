from typing import List, Tuple, Optional
import uuid

from src.domain.models import (
    User,
    RoleAssignment,
    Possibility,
    Decision,
    DecisionContract,
    DecisionStatus,
    SystemState,
    PossibilityStatus,
    DecisionLevel,
    DecisionHorizon,
    PossibilityOrigin,
    RoleType,
    AgentEvaluation,
    DecisionDossier
)

from src.domain.policy_engine import PolicyEngine, PolicySignal, AlertLevel
from src.domain.services import GovernanceService
from src.adapters.repositories import InMemoryRepository


class AegisApplicationService:
    """
    Use Case Layer Orchestrator.

    Responsibilities:
    - Fetch and validate domain entities
    - Derive institutional attributes (DecisionLevel, Horizon)
    - Invoke Governance and Policy engines
    - Aggregate AI evaluations into institutional artifacts
    - Respect SAFE_MODE constraints

    THIS LAYER IS THE SINGLE SOURCE OF TRUTH FOR THE UI.
    """

    def __init__(
        self,
        repository: InMemoryRepository,
        governance: GovernanceService,
        policy: PolicyEngine
    ):
        self.repo = repository
        self.governance = governance
        self.policy = policy

    # --------------------------------------------------
    # INTERNAL HELPERS
    # --------------------------------------------------

    def _derive_decision_level(self, possibility: Possibility) -> DecisionLevel:
        """
        Institutional classification rule.
        Deterministic. Not AI-driven. Not overridable.
        """
        if possibility.origin == PossibilityOrigin.HUMAN:
            return DecisionLevel.L3

        if possibility.origin == PossibilityOrigin.AI:
            return DecisionLevel.L2

        return DecisionLevel.L1

    def _check_safe_mode(self) -> List[PolicySignal]:
        decisors = self.repo.get_all_users()
        state = self.governance.evaluate_system_mode(decisors)

        signals: List[PolicySignal] = []
        if state == SystemState.SAFE_MODE:
            signals.append(
                PolicySignal(
                    policy_name="SAFE_MODE_ACTIVE",
                    level=AlertLevel.WARNING_RED,
                    message="System is in SAFE_MODE. Execution is suspended.",
                    context={}
                )
            )
        return signals

    # --------------------------------------------------
    # POSSIBILITY
    # --------------------------------------------------

    def create_possibility(
        self,
        title: str,
        description: str,
        origin: PossibilityOrigin,
        proposed_by: uuid.UUID
    ) -> Tuple[Possibility, List[PolicySignal]]:

        signals = self._check_safe_mode()

        user = self.repo.get_user(proposed_by)
        if not user:
            raise ValueError("Proposer does not exist")

        possibility = Possibility(
            title=title,
            description=description,
            origin=origin,
            proposed_by=user.id
        )

        self.repo.save_possibility(possibility)
        return possibility, signals

    # --------------------------------------------------
    # DECISION
    # --------------------------------------------------

    def propose_decision(
        self,
        possibility_id: uuid.UUID,
        decisor_id: uuid.UUID
    ) -> Tuple[Decision, List[PolicySignal]]:

        signals = self._check_safe_mode()

        user = self.repo.get_user(decisor_id)
        if not user:
            raise ValueError("Decisor does not exist")

        roles = self.repo.get_user_roles(user.id)

        possibility = self.repo.get_possibility(possibility_id)
        if not possibility:
            raise ValueError("Possibility does not exist")

        level = self._derive_decision_level(possibility)

        decision = Decision(
            title=f"Execute {possibility.title}",
            possibility_id=possibility.id,
            level=level,
            horizon=DecisionHorizon.NOW,
            decisor_id=user.id
        )

        if any(s.level == AlertLevel.WARNING_RED for s in signals):
            decision.status = DecisionStatus.WAITING
            self.repo.save_decision(decision)
            return decision, signals

        decision = self.governance.propose_decision(user, roles, decision)
        self.repo.save_decision(decision)

        domain_signals = self.policy.evaluate_decision_signals(
            decision,
            possibility,
            user,
            roles
        )
        signals.extend(domain_signals)

        return decision, signals

    def get_all_decisions_with_signals(self) -> List[Tuple[Decision, List[PolicySignal], Optional[DecisionDossier]]]:
        """
        Retrieves all decisions and aggregates them with their respective signals.
        Architecture: Use Case Layer remains the aggregator for the UI.
        """
        decisions = self.repo.get_all_decisions()
        results = []
        
        for dec in decisions:
            poss = self.repo.get_possibility(dec.possibility_id)
            user = self.repo.get_user(dec.decisor_id)
            roles = self.repo.get_user_roles(dec.decisor_id) if user else []
            
            signals = self.policy.evaluate_decision_signals(dec, poss, user, roles)
            
            # Fetch dossier if available (only for L2/L3 or analyzed decisions)
            dossier = None
            try:
                dossier = self.get_adversarial_dossier(dec.id)
            except:
                pass
                
            results.append((dec, signals, dossier))
            
        return results

    def get_all_decision_summaries(self) -> List[Tuple[Decision, List[PolicySignal]]]:
        """
        Retrieves all decisions and aggregates them with signals, excluding dossiers.
        Optimized for Roadmap navigation.
        """
        decisions = self.repo.get_all_decisions()
        results = []
        
        for dec in decisions:
            poss = self.repo.get_possibility(dec.possibility_id)
            user = self.repo.get_user(dec.decisor_id)
            roles = self.repo.get_user_roles(dec.decisor_id) if user else []
            
            signals = self.policy.evaluate_decision_signals(dec, poss, user, roles)
            results.append((dec, signals))
            
        return results

    def get_decision_with_signals(self, decision_id: uuid.UUID) -> Tuple[Decision, List[PolicySignal], Optional[DecisionDossier]]:
        """
        Fetches a single decision with its full institutional context.
        """
        dec = self.repo.get_decision(decision_id)
        if not dec:
            raise ValueError(f"Decision {decision_id} not found.")
            
        poss = self.repo.get_possibility(dec.possibility_id)
        user = self.repo.get_user(dec.decisor_id)
        roles = self.repo.get_user_roles(dec.decisor_id) if user else []
        
        signals = self.policy.evaluate_decision_signals(dec, poss, user, roles)
        
        dossier = None
        try:
            dossier = self.get_adversarial_dossier(dec.id)
        except:
            pass
            
        return dec, signals, dossier

    # --------------------------------------------------
    # ADVERSARIAL DOSSIER (🔥 UI CONSUMES THIS)
    # --------------------------------------------------

    def get_adversarial_dossier(
        self,
        decision_id: uuid.UUID
    ) -> DecisionDossier:
        """
        Produces the institutional Adversarial Dossier
        consumed directly by the UI.

        READ-ONLY institutional artifact.
        """

        decision = self.repo.get_decision(decision_id)
        if not decision:
            raise ValueError("Decision does not exist")

        evaluations: List[AgentEvaluation] = (
            self.repo.get_agent_evaluations(decision_id)
        )

        if not evaluations:
            raise ValueError("No agent evaluations found for decision")

        # Deterministic institutional synthesis (NO AI here)
        dossier = DecisionDossier(
            possibility_id=decision.possibility_id,
            agent_evaluations=evaluations,
            tradeoffs_explicit=[
                "Cost reduction versus compliance visibility",
                "Short-term savings versus forensic depth"
            ],
            points_of_disagreement=[
                e.agent_role for e in evaluations
                if e.risk_exposure_score > 5
            ],
            synthesis_summary=(
                "Multi-agent adversarial evaluation completed. "
                "Decision requires explicit human validation."
            ),
            proposed_retained_capability=round(
                sum(e.score for e in evaluations) / len(evaluations),
                2
            )
        )

        return dossier

    # --------------------------------------------------
    # CONTRACT
    # --------------------------------------------------

    def generate_contract(
        self,
        decision_id: uuid.UUID,
        intention: str,
        scope_included: str,
        scope_excluded: str
    ) -> DecisionContract:

        decision = self.repo.get_decision(decision_id)
        if not decision:
            raise ValueError("Decision does not exist")

        contract = DecisionContract(
            decision_id=decision.id,
            intention=intention,
            scope_included=scope_included,
            scope_excluded=scope_excluded,
            review_clause="Default Review",
            cr_proposed=80.0,
            cr_accepted=80.0,
            human_justification="Automated setup from engine"
        )

        self.repo.save_contract(contract)
        return contract

    # --------------------------------------------------
    # EXECUTION
    # --------------------------------------------------

    def execute_decision(
        self,
        decision_id: uuid.UUID,
        executor_id: uuid.UUID
    ) -> Tuple[Decision, List[PolicySignal]]:

        signals = self._check_safe_mode()

        user = self.repo.get_user(executor_id)
        if not user:
            raise ValueError("Executor does not exist")

        decision = self.repo.get_decision(decision_id)
        if not decision:
            raise ValueError("Decision does not exist")

        roles = self.repo.get_user_roles(executor_id)
        possibility = self.repo.get_possibility(decision.possibility_id)

        if any(s.level == AlertLevel.WARNING_RED for s in signals):
            decision.status = DecisionStatus.WAITING
            self.repo.save_decision(decision)
            return decision, signals

        self.governance.execute_decision(
            user,
            roles,
            decision,
            contract=None
        )

        decision.status = DecisionStatus.EXECUTED
        self.repo.save_decision(decision)

        domain_signals = self.policy.evaluate_decision_signals(
            decision,
            possibility,
            user,
            roles
        )
        signals.extend(domain_signals)

        return decision, signals