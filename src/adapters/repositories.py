from typing import List, Optional, Dict, Any
import uuid
from src.domain.models import User, RoleAssignment, Possibility, Decision, DecisionContract, AgentEvaluation

class InMemoryRepository:
    """
    Adapter layer for persistence.
    This InMemoryRepository is a reference implementation for tests and local runs.
    Production repositories must respect the same append-only and immutability guarantees.
    """
    def __init__(self):
        self._users: Dict[uuid.UUID, User] = {}
        self._roles: Dict[uuid.UUID, RoleAssignment] = {}
        self._possibilities: Dict[uuid.UUID, Possibility] = {}
        self._decisions: Dict[uuid.UUID, Decision] = {}
        self._contracts: Dict[uuid.UUID, DecisionContract] = {}
        self._agent_evaluations: Dict[uuid.UUID, List[AgentEvaluation]] = {}
        self._access_logs: List[Any] = []
        self._ai_logs: List[Any] = []
        self._foundational_act = None  # Single slot — only one may exist

        # Seed mock Founder for UI testing
        from src.domain.models import RoleType, ScopeLevel, RoleScope, UserStatus
        mock_user = User(
            id=uuid.UUID("550e8400-e29b-41d4-a716-446655440000"),
            name="Mock Founder",
            email="founder@aegis.os",
            status=UserStatus.ACTIVE
        )
        self.save_user(mock_user)
        
        mock_role = RoleAssignment(
            user_id=mock_user.id,
            role=RoleType.DECISOR,
            scope=RoleScope(level=ScopeLevel.HOLDING)
        )
        self.save_role(mock_role)

    def get_user(self, user_id: uuid.UUID) -> Optional[User]:
        return self._users.get(user_id)

    def save_user(self, user: User) -> None:
        self._users[user.id] = user

    def get_all_users(self) -> List[User]:
        return list(self._users.values())

    def get_user_roles(self, user_id: uuid.UUID) -> List[RoleAssignment]:
        return [r for r in self._roles.values() if r.user_id == user_id]

    def save_role(self, role: RoleAssignment) -> None:
        self._roles[role.id] = role

    def get_possibility(self, possibility_id: uuid.UUID) -> Optional[Possibility]:
        return self._possibilities.get(possibility_id)

    def save_possibility(self, possibility: Possibility) -> None:
        self._possibilities[possibility.id] = possibility

    def get_decision(self, decision_id: uuid.UUID) -> Optional[Decision]:
        return self._decisions.get(decision_id)

    def save_decision(self, decision: Decision) -> None:
        self._decisions[decision.id] = decision

    def get_all_decisions(self) -> List[Decision]:
        # For InMemoryRepository, we assume _decisions only stores the latest version
        # or that versioning is not explicitly handled at this layer for simplicity.
        # If multiple versions of a decision could exist with the same ID,
        # additional logic would be needed here to pick the "latest".
        return list(self._decisions.values())

    def get_contract(self, contract_id: uuid.UUID) -> Optional[DecisionContract]:
        return self._contracts.get(contract_id)

    def save_contract(self, contract: DecisionContract) -> None:
        # Rule Enforced in domain: Append-only logic
        # We simulate append-only by throwing an error if trying to overwrite an existing UUID
        if contract.id in self._contracts:
            raise ValueError(f"Contract {contract.id} already exists. Append-only violation in memory space.")
        self._contracts[contract.id] = contract

    def save_access_log(self, log: Any) -> None:
        self._access_logs.append(log)

    def save_ai_log(self, log: Any) -> None:
        self._ai_logs.append(log)

    def get_foundational_act(self):
        return self._foundational_act

    def save_foundational_act(self, act) -> None:
        if self._foundational_act is not None:
            raise ValueError("FoundationalAct already exists. Append-only violation.")
        self._foundational_act = act

    def save_agent_evaluation(self, decision_id: uuid.UUID, evaluation: AgentEvaluation) -> None:
        if decision_id not in self._agent_evaluations:
            self._agent_evaluations[decision_id] = []
        self._agent_evaluations[decision_id].append(evaluation)

    def get_agent_evaluations(self, decision_id: uuid.UUID) -> List[AgentEvaluation]:
        return self._agent_evaluations.get(decision_id, [])
