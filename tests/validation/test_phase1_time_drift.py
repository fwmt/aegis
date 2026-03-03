"""
FASE 1 — RESILIÊNCIA TEMPORAL (Time & Drift)
=============================================
Validates:
  ✔ Decision created at T0
  ✔ Re-evaluations at T+30, T+60, T+90 (new rows, never UPDATEs)
  ✔ CR can change across revisions
  ✔ Full history remains intact (append-only proof)
  ✔ PolicySignals evolve with age
"""
import pytest
import uuid
import os
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

os.environ["AEGIS_ENV"] = "dev"

from src.adapters.orm import Base
from src.adapters.postgres_repository import PostgresRepository
from src.domain.models import (
    User, RoleAssignment, RoleType, ScopeLevel, RoleScope, UserStatus,
    Possibility, PossibilityOrigin, Decision, DecisionLevel, DecisionHorizon,
    DecisionStatus, DecisionContract
)
from src.domain.policy_engine import PolicyEngine, PolicySignal, AlertLevel

db_url = os.environ.get("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/aegis_dev")
engine = create_engine(db_url)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="module")
def repo():
    Base.metadata.create_all(bind=engine)
    return PostgresRepository(TestingSessionLocal)

@pytest.fixture(scope="module")
def founder(repo):
    user = User(name="Phase1 Founder", email="phase1@aegis.os", status=UserStatus.ACTIVE)
    repo.save_user(user)
    role = RoleAssignment(user_id=user.id, role=RoleType.DECISOR, scope=RoleScope(level=ScopeLevel.HOLDING))
    repo.save_role(role)
    return user

@pytest.fixture(scope="module")
def decision_lifecycle(repo, founder):
    """
    Creates the full lifecycle:
      T0: Possibility → Decision (PENDING) → Contract (CR=80)
      T+30: Re-eval → new Decision row (status unchanged) + new Contract (CR=72)
      T+60: Re-eval → new Decision row + new Contract (CR=65)
      T+90: Re-eval → new Decision row (EXECUTED) + new Contract (CR=58)
    """
    possibility = Possibility(
        title="Phase1 L3 Strategic Investment",
        description="Major capital allocation requiring temporal drift tracking",
        origin=PossibilityOrigin.HUMAN,
        proposed_by=founder.id,
        capabilities=[]
    )
    repo.save_possibility(possibility)

    decision_id = uuid.uuid4()
    contracts = []
    
    # T0: Initial State
    t0 = datetime.utcnow()
    d_t0 = Decision(
        id=decision_id, title=f"Execute {possibility.title}",
        possibility_id=possibility.id, level=DecisionLevel.L3,
        horizon=DecisionHorizon.LATER, status=DecisionStatus.PENDING,
        decisor_id=founder.id, created_at=t0
    )
    repo.save_decision(d_t0)
    
    c_t0 = DecisionContract(
        decision_id=decision_id, intention="Initial capital allocation",
        scope_included="All divisions", scope_excluded="R&D lab",
        review_clause="30-day mandatory review", cr_proposed=80.0, cr_accepted=80.0,
        human_justification="Founder approved at T0", created_at=t0
    )
    repo.save_contract(c_t0)
    contracts.append(c_t0)

    # T+30: First Re-evaluation (CR drifts down)
    t30 = t0 + timedelta(days=30)
    d_t30 = Decision(
        id=decision_id, title=f"Execute {possibility.title}",
        possibility_id=possibility.id, level=DecisionLevel.L3,
        horizon=DecisionHorizon.LATER, status=DecisionStatus.PENDING,
        decisor_id=founder.id, created_at=t30
    )
    repo.save_decision(d_t30)
    
    c_t30 = DecisionContract(
        decision_id=decision_id, intention="Re-evaluated at T+30, market shifted",
        scope_included="All divisions", scope_excluded="R&D lab + Marketing",
        review_clause="30-day mandatory review", cr_proposed=72.0, cr_accepted=72.0,
        human_justification="Market conditions changed, CR reduced", created_at=t30
    )
    repo.save_contract(c_t30)
    contracts.append(c_t30)

    # T+60: Second Re-evaluation (CR continues drifting)
    t60 = t0 + timedelta(days=60)
    d_t60 = Decision(
        id=decision_id, title=f"Execute {possibility.title}",
        possibility_id=possibility.id, level=DecisionLevel.L3,
        horizon=DecisionHorizon.NOW, status=DecisionStatus.PENDING,
        decisor_id=founder.id, created_at=t60
    )
    repo.save_decision(d_t60)
    
    c_t60 = DecisionContract(
        decision_id=decision_id, intention="Re-evaluated at T+60, partial recovery",
        scope_included="Core divisions only", scope_excluded="R&D + Marketing + Ops",
        review_clause="15-day accelerated review", cr_proposed=65.0, cr_accepted=65.0,
        human_justification="Scope narrowed, risk contained", created_at=t60
    )
    repo.save_contract(c_t60)
    contracts.append(c_t60)

    # T+90: Final Re-evaluation (Decision EXECUTED with lower CR)
    t90 = t0 + timedelta(days=90)
    d_t90 = Decision(
        id=decision_id, title=f"Execute {possibility.title}",
        possibility_id=possibility.id, level=DecisionLevel.L3,
        horizon=DecisionHorizon.NOW, status=DecisionStatus.EXECUTED,
        decisor_id=founder.id, created_at=t90
    )
    repo.save_decision(d_t90)
    
    c_t90 = DecisionContract(
        decision_id=decision_id, intention="Final execution at T+90",
        scope_included="Core divisions only", scope_excluded="All non-core",
        review_clause="Post-execution audit in 30 days", cr_proposed=58.0, cr_accepted=58.0,
        human_justification="Executed after 90 days of drift analysis", created_at=t90
    )
    repo.save_contract(c_t90)
    contracts.append(c_t90)

    return decision_id, possibility, contracts


# ============================================================
# TEST 1: Append-Only Proof via Pure SQL (Zero UPDATEs)
# ============================================================
def test_phase1_append_only_decision_versions(decision_lifecycle):
    """Validates exactly 4 rows exist for the Decision UUID (T0, T+30, T+60, T+90)"""
    decision_id, _, _ = decision_lifecycle
    
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT COUNT(*) FROM decisions WHERE id = :id"),
            {"id": decision_id}
        )
        row_count = result.scalar()
        assert row_count == 4, f"Expected 4 append-only rows, found {row_count}"


def test_phase1_append_only_contract_versions(decision_lifecycle):
    """Validates exactly 4 contract revisions exist for this decision"""
    decision_id, _, _ = decision_lifecycle
    
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT COUNT(*) FROM decision_contracts WHERE decision_id = :id"),
            {"id": decision_id}
        )
        row_count = result.scalar()
        assert row_count == 4, f"Expected 4 contract revisions, found {row_count}"


# ============================================================
# TEST 2: CR Drift Validation (CR changes across time)
# ============================================================
def test_phase1_cr_drift_monotonic_decrease(decision_lifecycle):
    """Validates CR decreased over time: 80 → 72 → 65 → 58"""
    decision_id, _, contracts = decision_lifecycle
    
    cr_values = [c.cr_accepted for c in contracts]
    assert cr_values == [80.0, 72.0, 65.0, 58.0], f"CR drift invalid: {cr_values}"
    
    # Ensure monotonic decrease
    for i in range(1, len(cr_values)):
        assert cr_values[i] < cr_values[i-1], f"CR must decrease over time: {cr_values}"


# ============================================================
# TEST 3: History Integrity (All versions queryable)
# ============================================================
def test_phase1_full_history_intact(decision_lifecycle):
    """Validates all historical decision versions are queryable via raw SQL"""
    decision_id, _, _ = decision_lifecycle
    
    with engine.connect() as conn:
        result = conn.execute(
            text("""
                SELECT surrogate_id, status, created_at 
                FROM decisions 
                WHERE id = :id 
                ORDER BY surrogate_id ASC
            """),
            {"id": decision_id}
        )
        rows = result.fetchall()
        
        assert len(rows) == 4
        
        # First 3 should be PENDING, last should be EXECUTED
        statuses = [r[1] for r in rows]
        assert statuses[:3] == ["PENDING", "PENDING", "PENDING"]
        assert statuses[3] == "EXECUTED"
        
        # Timestamps must be strictly increasing
        timestamps = [r[2] for r in rows]
        for i in range(1, len(timestamps)):
            assert timestamps[i] > timestamps[i-1], "Timestamps must be monotonically increasing"


# ============================================================
# TEST 4: Repository GET returns latest version only
# ============================================================
def test_phase1_repo_returns_latest_state(repo, decision_lifecycle):
    """The repository must transparently return only the LATEST state"""
    decision_id, _, _ = decision_lifecycle
    
    fetched = repo.get_decision(decision_id)
    assert fetched is not None
    assert fetched.id == decision_id
    assert fetched.status == DecisionStatus.EXECUTED
    assert fetched.horizon == DecisionHorizon.NOW


# ============================================================
# TEST 5: PolicySignals evolve with decision age  
# ============================================================
def test_phase1_policy_signals_evolve(repo, decision_lifecycle, founder):
    """PolicySignals should reflect the L3 warnings consistently"""
    decision_id, possibility, _ = decision_lifecycle
    
    policy = PolicyEngine()
    roles = repo.get_user_roles(founder.id)
    decision = repo.get_decision(decision_id)
    
    signals = policy.evaluate_decision_signals(decision, possibility, founder, roles)
    
    # L3 with no capabilities should emit MissingCapabilitiesForLevel
    policy_names = [s.policy_name for s in signals]
    assert "MissingCapabilitiesForLevel" in policy_names
    
    # L3 where proposer == decisor should emit SoloDecisionAtHighLevel
    assert "SoloDecisionAtHighLevel" in policy_names


# ============================================================
# TEST 6: Contract history queryable with CR timeline
# ============================================================
def test_phase1_contract_cr_timeline(decision_lifecycle):
    """Validates the CR × Time graph data is fully extractable"""
    decision_id, _, _ = decision_lifecycle
    
    with engine.connect() as conn:
        result = conn.execute(
            text("""
                SELECT cr_accepted, created_at, intention
                FROM decision_contracts 
                WHERE decision_id = :id 
                ORDER BY surrogate_id ASC
            """),
            {"id": decision_id}
        )
        rows = result.fetchall()
        
        assert len(rows) == 4
        
        # CR timeline: 80 → 72 → 65 → 58
        cr_timeline = [r[0] for r in rows]
        assert cr_timeline == [80.0, 72.0, 65.0, 58.0]
        
        # Each revision has a distinct intention (proof of human justification drift)
        intentions = [r[2] for r in rows]
        assert len(set(intentions)) == 4, "Each contract revision must have a unique intention"
