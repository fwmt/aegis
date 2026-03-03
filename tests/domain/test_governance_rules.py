import pytest
import uuid
from datetime import datetime, timedelta
from src.domain.models import (
    User, UserStatus, RoleAssignment, RoleScope, ScopeLevel, RoleType, CapabilityTag,
    Possibility, PossibilityOrigin, PossibilityStatus, Decision, DecisionLevel, DecisionHorizon, DecisionStatus,
    DecisionContract, DecisionResponsibility, ActionType, AccessLog, DecisionConflict, ConflictType, 
    Event, EventType, Incident, IncidentSeverity, IncidentCategory, IncidentStatus, SystemState
)
from src.domain.exceptions import (
    UnauthorizedRoleError, InvalidStatusTransitionError, ImmutableDecisionError, AICapabilityViolationError
)
# We will create a GovernanceService in src/domain/services.py to handle operations
# that involve checking these cross-entity rules.
from src.domain.services import GovernanceService

def test_hls_01_founder_solo():
    """Um usuário pode acumular todos os papéis. Decisão L3 com 1 usuário => PASS."""
    service = GovernanceService()
    founder = User(name="Founder", email="founder@aegis.os")
    
    # Assign all roles
    roles = [
        RoleAssignment(
            user_id=founder.id, role=rt,
            scope=RoleScope(level=ScopeLevel.HOLDING),
            valid_until=datetime.utcnow() + timedelta(days=365)
        )
        for rt in RoleType
    ]
    
    # Create possibility
    possibility = Possibility(
        title="Acquire Company X", description="Strategic M&A", origin=PossibilityOrigin.HUMAN,
        proposed_by=founder.id, status=PossibilityStatus.PROMOTED
    )
    
    # Make decision
    decision = Decision(
        title="Execute Acquisition", possibility_id=possibility.id,
        level=DecisionLevel.L3, horizon=DecisionHorizon.NOW, decisor_id=founder.id
    )
    
    # Contract
    contract = DecisionContract(
        decision_id=decision.id, intention="Buy X for integration", scope_included="All assets", scope_excluded="Liabilities",
        review_clause="Next year", cr_proposed=90.0, cr_accepted=90.0, human_justification="Fits vision"
    )
    
    # Action execution (this should pass without UnauthorizedRoleError)
    result = service.execute_decision(user=founder, roles=roles, decision=decision, contract=contract)
    assert result is True

def test_hls_02_entrada_de_colaborador():
    """Usuário nasce sem poder. Não vê decisões sensíveis => PASS."""
    service = GovernanceService()
    new_user = User(name="New Guy", email="new@aegis.os")
    roles = [] # No roles
    
    with pytest.raises(UnauthorizedRoleError):
        service.access_resource(user=new_user, roles=roles, resource_type="Decision", resource_id="sensitive-123", action=ActionType.READ)

def test_hls_03_afastamento():
    """Disponibilidade != autoridade. Decisor away => decisões L3 = WAITING"""
    service = GovernanceService()
    founder = User(name="Founder", email="founder@aegis.os", status=UserStatus.AWAY)
    roles = [RoleAssignment(user_id=founder.id, role=RoleType.DECISOR, scope=RoleScope(level=ScopeLevel.HOLDING), valid_until=datetime.utcnow() + timedelta(days=365))]
    
    decision = Decision(title="Major Launch", possibility_id=uuid.uuid4(), level=DecisionLevel.L3, horizon=DecisionHorizon.NOW, decisor_id=founder.id)
    
    result_decision = service.propose_decision(user=founder, roles=roles, decision=decision)
    assert result_decision.status == DecisionStatus.WAITING

def test_hls_04_desligamento():
    """inactive; papéis expiram; histórico preservado. acesso pós-desligamento => FAIL"""
    service = GovernanceService()
    fired_user = User(name="Fired", email="fired@aegis.os", status=UserStatus.INACTIVE)
    # Assume roles are valid in DB logically but user is inactive
    roles = [RoleAssignment(user_id=fired_user.id, role=RoleType.DECISOR, scope=RoleScope(level=ScopeLevel.HOLDING), valid_until=datetime.utcnow() + timedelta(days=365))]
    
    with pytest.raises(UnauthorizedRoleError):
        service.access_resource(user=fired_user, roles=roles, resource_type="Decision", resource_id="some-id", action=ActionType.READ)

def test_hls_05_fundador_ausente():
    """Modo seguro automático; escala bloqueada. ausência do decisor => SAFE MODE"""
    service = GovernanceService()
    # Founder is INACTIVE or AWAY without backup
    founder = User(name="Founder", email="founder@aegis.os", status=UserStatus.AWAY)
    
    # Try to execute a pending scale/execution
    decision = Decision(title="Scale Infrastructure", possibility_id=uuid.uuid4(), level=DecisionLevel.L2, horizon=DecisionHorizon.NOW, decisor_id=founder.id)
    
    # System evaluates state
    state = service.evaluate_system_mode(decisors=[founder])
    assert state == SystemState.SAFE_MODE

def test_s_01_edit_past_decision():
    """editar decisão passada => FAIL"""
    service = GovernanceService()
    contract = DecisionContract(decision_id=uuid.uuid4(), intention="Original", scope_included="", scope_excluded="", review_clause="", cr_proposed=1, cr_accepted=1, human_justification="")
    
    with pytest.raises(ImmutableDecisionError):
        service.update_contract(contract, new_intention="Changed")

def test_s_03_ai_outside_contract():
    """IA fora do contrato => FAIL. IA nunca decide, executa ou prioriza."""
    service = GovernanceService()
    ai_user = User(name="AI Agent", email="ai@local", status=UserStatus.ACTIVE) # AI represented as system user or explicit origin
    
    possibility = Possibility(title="AI Plan", description="AI creates", origin=PossibilityOrigin.AI, proposed_by=ai_user.id)
    
    decision = Decision(title="AI Decides", possibility_id=possibility.id, level=DecisionLevel.L1, horizon=DecisionHorizon.NOW, decisor_id=ai_user.id)
    
    with pytest.raises(AICapabilityViolationError):
        service.validate_decision_creation(decision, origin=PossibilityOrigin.AI)
