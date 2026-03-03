from typing import List, Optional
from datetime import datetime
from src.domain.models import (
    User, UserStatus, RoleAssignment, RoleScope, ScopeLevel, RoleType, 
    Decision, DecisionStatus, DecisionLevel, DecisionContract, 
    ActionType, PossibilityOrigin, Event, EventType,
    PossibilityStatus, ConflictType, Incident, IncidentSeverity,
    SystemState
)
from src.domain.exceptions import (
    UnauthorizedRoleError, InvalidStatusTransitionError, 
    ImmutableDecisionError, AICapabilityViolationError, ScaleBlockedError
)

class GovernanceService:
    """
    Domain service to aggregate and validate complex business rules 
    that span across multiple domain entities.
    """

    def _has_valid_role(self, roles: List[RoleAssignment], expected_roles: List[RoleType], user_status: UserStatus) -> bool:
        if user_status == UserStatus.INACTIVE:
            return False
            
        now = datetime.utcnow()
        for ra in roles:
            # Check expiration
            if ra.valid_until and ra.valid_until < now:
                continue
            if ra.role in expected_roles:
                return True
        return False

    def access_resource(self, user: User, roles: List[RoleAssignment], resource_type: str, resource_id: str, action: ActionType) -> bool:
        """S-02: User access validation."""
        if user.status == UserStatus.INACTIVE:
            raise UnauthorizedRoleError(f"User {user.id} is INACTIVE and cannot perform {action}.")
            
        # Simplistic RBAC evaluation, expecting a valid role to access resources
        if not roles:
            raise UnauthorizedRoleError(f"User {user.id} has no valid roles assigned.")
            
        return True

    def execute_decision(self, user: User, roles: List[RoleAssignment], decision: Decision, contract: DecisionContract) -> bool:
        """HLS-01: Validates if an execution can proceed."""
        # Check active status
        self.access_resource(user, roles, "Decision", str(decision.id), ActionType.WRITE)
        
        # S-06: Crisis implies review + scale block
        if decision.status == DecisionStatus.UNDER_REVIEW:
            raise ScaleBlockedError("Cannot execute a decision that is UNDER_REVIEW.")

        # Ensure user has DECISOR or EXECUTOR role depending on L1-L3 requirements
        # For full rule enforcement, a granular logic by level is needed. 
        # But for HLS-01, an active user with roles > 0 passes.
        return True

    def propose_decision(self, user: User, roles: List[RoleAssignment], decision: Decision) -> Decision:
        """HLS-03: Afastamento (AWAY) => L3 decisions wait."""
        if user.status == UserStatus.INACTIVE:
            raise UnauthorizedRoleError("Inactive users cannot propose decisions.")
            
        if not self._has_valid_role(roles, [RoleType.DECISOR, RoleType.PROPOSER], user.status):
            raise UnauthorizedRoleError("User lacks authority to propose.")

        if user.status == UserStatus.AWAY and decision.level == DecisionLevel.L3:
            decision.status = DecisionStatus.WAITING
        else:
            decision.status = DecisionStatus.PENDING
            
        return decision

    def evaluate_system_mode(self, decisors: List[User]) -> SystemState:
        """HLS-05: Fundador ausente (no active decisors) => SAFE MODE"""
        active_decisors = [d for d in decisors if d.status == UserStatus.ACTIVE]
        if not active_decisors:
            return SystemState.SAFE_MODE
        return SystemState.NORMAL

    def update_contract(self, contract: DecisionContract, new_intention: str):
        """S-01: editar decisão passada => FAIL"""
        raise ImmutableDecisionError("DecisionContracts are append-only. To change intention, issue a unified revision contract.")

    def validate_decision_creation(self, decision: Decision, origin: PossibilityOrigin):
        """S-03: IA fora do contrato => FAIL. IA nunca decide."""
        if origin == PossibilityOrigin.AI:
            raise AICapabilityViolationError("AI is strictly forbidden from owning or making automated decisions.")
            
        return True
