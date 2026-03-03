from typing import List, Dict, Any
from enum import Enum
from pydantic import BaseModel

from src.domain.models import (
    Possibility,
    Decision,
    DecisionLevel,
    User,
    RoleAssignment
)


class AlertLevel(str, Enum):
    """
    Alert severity emitted by the Policy Engine.

    IMPORTANT:
    - Policy NEVER blocks execution
    - Governance decides how to react to these signals
    """
    INFO_GREEN = "INFO_GREEN"
    WARNING_YELLOW = "WARNING_YELLOW"
    WARNING_RED = "WARNING_RED"
    CRITICAL = "CRITICAL"


class PolicySignal(BaseModel):
    """
    Immutable policy signal emitted during decision evaluation.
    """
    policy_name: str
    level: AlertLevel
    message: str
    context: Dict[str, Any]


class PolicyEngine:
    """
    Policy Engine (AUTORIDADE)

    - Evaluates institutional rules
    - Emits warnings, alerts and risk indicators
    - NEVER mutates domain state
    - NEVER blocks a human decision
    """

    def evaluate_decision_signals(
        self,
        decision: Decision,
        possibility: Possibility,
        decisor: User,
        roles: List[RoleAssignment]
    ) -> List[PolicySignal]:

        signals: List[PolicySignal] = []

        # --------------------------------------------------
        # Rule 1: High-level decisions require capabilities
        # --------------------------------------------------
        if decision.level in {DecisionLevel.L2, DecisionLevel.L3}:
            if not possibility or not possibility.capabilities:
                signals.append(
                    PolicySignal(
                        policy_name="MissingCapabilitiesForHighLevelDecision",
                        level=AlertLevel.WARNING_YELLOW,
                        message=(
                            f"Decision {decision.id} is classified as {decision.level} "
                            "but no explicit capability tags were associated."
                        ),
                        context={
                            "decision_id": str(decision.id),
                            "decision_level": decision.level.value
                        }
                    )
                )

        # --------------------------------------------------
        # Rule 2: Solo proposer & decisor at L3
        # --------------------------------------------------
        if (
            decision.level == DecisionLevel.L3
            and decisor
            and possibility.proposed_by == decisor.id
        ):
            signals.append(
                PolicySignal(
                    policy_name="SoloAuthorityAtCriticalDecisionLevel",
                    level=AlertLevel.WARNING_RED,
                    message=(
                        "L3 decision proposed and authorized by the same actor. "
                        "This concentration of authority increases institutional risk."
                    ),
                    context={
                        "user_id": str(decisor.id),
                        "decision_id": str(decision.id)
                    }
                )
            )

        return signals