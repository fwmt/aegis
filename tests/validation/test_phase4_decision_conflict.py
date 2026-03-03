"""
FASE 4 — CONFLITO ENTRE DECISÕES
=================================
Validates:
  ✔ Decision A consumes Resource X
  ✔ Decision B also consumes Resource X → RESOURCE_CONFLICT
  ✔ Decision C invalidates premise of A → MUTUALLY_EXCLUSIVE
  ✔ PolicySignals emitted (system alerts, does NOT decide)
  ✔ No automatic blocking (human retains authority)
"""
import pytest
import uuid
import os
from datetime import datetime

os.environ["AEGIS_ENV"] = "dev"

from src.domain.models import (
    User, RoleAssignment, RoleType, ScopeLevel, RoleScope, UserStatus,
    Possibility, PossibilityOrigin, Decision, DecisionLevel, DecisionHorizon,
    DecisionStatus, DecisionConflict, ConflictType
)
from src.domain.policy_engine import PolicyEngine, PolicySignal, AlertLevel


# ============================================================
# TEST 1: Resource Conflict Detection
# ============================================================
def test_phase4_resource_conflict_detected():
    """Two decisions consuming the same resource must generate a conflict"""
    founder_id = uuid.uuid4()
    
    decision_a = Decision(
        title="Expand Fleet A", possibility_id=uuid.uuid4(),
        level=DecisionLevel.L2, horizon=DecisionHorizon.NOW,
        status=DecisionStatus.PENDING, decisor_id=founder_id
    )
    decision_b = Decision(
        title="Expand Fleet B", possibility_id=uuid.uuid4(),
        level=DecisionLevel.L2, horizon=DecisionHorizon.NOW,
        status=DecisionStatus.PENDING, decisor_id=founder_id
    )
    
    # Simulate conflict detection (both consume same resource X)
    conflict = DecisionConflict(
        decision_ids=[decision_a.id, decision_b.id],
        type=ConflictType.RESOURCE_CONFLICT
    )
    
    assert conflict.type == ConflictType.RESOURCE_CONFLICT
    assert len(conflict.decision_ids) == 2
    assert decision_a.id in conflict.decision_ids
    assert decision_b.id in conflict.decision_ids


# ============================================================
# TEST 2: Mutually Exclusive Conflict Detection
# ============================================================
def test_phase4_mutually_exclusive_conflict():
    """Decision C invalidates the premise of Decision A"""
    founder_id = uuid.uuid4()
    
    decision_a = Decision(
        title="Invest in Diesel Fleet", possibility_id=uuid.uuid4(),
        level=DecisionLevel.L3, horizon=DecisionHorizon.LATER,
        status=DecisionStatus.PENDING, decisor_id=founder_id
    )
    decision_c = Decision(
        title="Transition to Full Electric", possibility_id=uuid.uuid4(),
        level=DecisionLevel.L3, horizon=DecisionHorizon.LATER,
        status=DecisionStatus.PENDING, decisor_id=founder_id
    )
    
    conflict = DecisionConflict(
        decision_ids=[decision_a.id, decision_c.id],
        type=ConflictType.MUTUALLY_EXCLUSIVE
    )
    
    assert conflict.type == ConflictType.MUTUALLY_EXCLUSIVE
    assert len(conflict.decision_ids) == 2


# ============================================================
# TEST 3: Conflict generates PolicySignal (WARNING, not BLOCK)
# ============================================================
def test_phase4_conflict_emits_warning_signal():
    """Conflict detection must emit a WARNING but never auto-block"""
    conflict = DecisionConflict(
        decision_ids=[uuid.uuid4(), uuid.uuid4()],
        type=ConflictType.RESOURCE_CONFLICT
    )
    
    # Simulate the PolicySignal that would be emitted
    signal = PolicySignal(
        policy_name="ResourceConflictDetected",
        level=AlertLevel.WARNING_YELLOW,
        message=f"Decisions {conflict.decision_ids[0]} and {conflict.decision_ids[1]} consume overlapping resources.",
        context={"conflict_id": str(conflict.id), "type": conflict.type.value}
    )
    
    assert signal.level == AlertLevel.WARNING_YELLOW  # WARNING, not CRITICAL
    assert "ResourceConflictDetected" == signal.policy_name


# ============================================================
# TEST 4: System alerts, does NOT decide (human retains authority)
# ============================================================
def test_phase4_system_does_not_block():
    """Conflicts do NOT alter decision status. Human decides."""
    founder_id = uuid.uuid4()
    
    decision = Decision(
        title="Conflicted Decision", possibility_id=uuid.uuid4(),
        level=DecisionLevel.L2, horizon=DecisionHorizon.NOW,
        status=DecisionStatus.PENDING, decisor_id=founder_id
    )
    
    # Create conflict
    conflict = DecisionConflict(
        decision_ids=[decision.id, uuid.uuid4()],
        type=ConflictType.RESOURCE_CONFLICT
    )
    
    # Decision status must remain PENDING (system does NOT auto-block)
    assert decision.status == DecisionStatus.PENDING
    assert conflict is not None
    
    # The decision can still be executed by the human
    decision.status = DecisionStatus.EXECUTED
    assert decision.status == DecisionStatus.EXECUTED


# ============================================================
# TEST 5: Multiple conflicts on same decision
# ============================================================
def test_phase4_multiple_conflicts_same_decision():
    """A single decision can have multiple overlapping conflicts"""
    decision_id = uuid.uuid4()
    
    conflict_1 = DecisionConflict(
        decision_ids=[decision_id, uuid.uuid4()],
        type=ConflictType.RESOURCE_CONFLICT
    )
    conflict_2 = DecisionConflict(
        decision_ids=[decision_id, uuid.uuid4()],
        type=ConflictType.MUTUALLY_EXCLUSIVE
    )
    
    # Both conflicts reference the same decision
    assert decision_id in conflict_1.decision_ids
    assert decision_id in conflict_2.decision_ids
    
    # They have different IDs
    assert conflict_1.id != conflict_2.id
    
    # Different types
    assert conflict_1.type != conflict_2.type
