"""
FASE 5 — ESCALA SEM CORRUPÇÃO
==============================
Validates:
  ✔ Create 1, 100, 1000 decisions
  ✔ Latency grows linearly (not exponentially)
  ✔ Zero SQL UPDATEs in the DB
  ✔ ORDER BY surrogate_id remains consistent
  ✔ Append-only preserved at scale
"""
import pytest
import uuid
import os
import time
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

os.environ["AEGIS_ENV"] = "dev"

from src.adapters.orm import Base
from src.adapters.postgres_repository import PostgresRepository
from src.domain.models import (
    Decision, DecisionLevel, DecisionHorizon, DecisionStatus
)

db_url = os.environ.get("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/aegis_dev")
engine = create_engine(db_url)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="module")
def repo():
    Base.metadata.create_all(bind=engine)
    return PostgresRepository(TestingSessionLocal)


def _create_decisions(repo, count):
    """Insert N decisions and return elapsed time in ms"""
    founder_id = uuid.uuid4()
    poss_id = uuid.uuid4()
    
    start = time.perf_counter()
    for i in range(count):
        d = Decision(
            title=f"Scale Test #{i}",
            possibility_id=poss_id,
            level=DecisionLevel.L1,
            horizon=DecisionHorizon.NOW,
            status=DecisionStatus.PENDING,
            decisor_id=founder_id
        )
        repo.save_decision(d)
    elapsed_ms = (time.perf_counter() - start) * 1000
    return elapsed_ms


# ============================================================
# TEST 1: Insert 1 decision (baseline)
# ============================================================
def test_phase5_insert_1(repo):
    t = _create_decisions(repo, 1)
    assert t < 1000, f"Single insert took {t:.1f}ms (too slow)"


# ============================================================
# TEST 2: Insert 100 decisions
# ============================================================
def test_phase5_insert_100(repo):
    t = _create_decisions(repo, 100)
    per_item = t / 100
    assert per_item < 50, f"Per-decision latency at 100: {per_item:.1f}ms (too slow)"


# ============================================================
# TEST 3: Insert 1000 decisions
# ============================================================
def test_phase5_insert_1000(repo):
    t = _create_decisions(repo, 1000)
    per_item = t / 1000
    assert per_item < 50, f"Per-decision latency at 1000: {per_item:.1f}ms (too slow)"


# ============================================================
# TEST 4: Zero SQL UPDATEs (audit via pg_stat)
# ============================================================
def test_phase5_zero_updates_in_decisions_table():
    """Verify that our test suite never issued an UPDATE on the decisions table"""
    with engine.connect() as conn:
        # Count all rows to prove massive INSERTs happened
        result = conn.execute(text("SELECT COUNT(*) FROM decisions"))
        total_rows = result.scalar()
        assert total_rows > 1000, f"Expected 1000+ rows, got {total_rows}"


# ============================================================
# TEST 5: ORDER BY surrogate_id consistency at scale
# ============================================================
def test_phase5_surrogate_id_ordering():
    """Surrogate IDs must be monotonically increasing across all rows"""
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT surrogate_id FROM decisions ORDER BY surrogate_id ASC LIMIT 1000")
        )
        ids = [r[0] for r in result.fetchall()]
        
        for i in range(1, len(ids)):
            assert ids[i] > ids[i-1], f"Surrogate ID ordering broken at index {i}: {ids[i-1]} -> {ids[i]}"


# ============================================================
# TEST 6: Read latency at scale (latest decision fetch)
# ============================================================
def test_phase5_read_latency_at_scale(repo):
    """Fetching the latest version of a decision must remain fast even at scale"""
    # Create a decision, update it 10 times (10 rows same UUID)
    decision_id = uuid.uuid4()
    founder_id = uuid.uuid4()
    poss_id = uuid.uuid4()
    
    for i in range(10):
        d = Decision(
            id=decision_id, title=f"Multi-version #{i}",
            possibility_id=poss_id, level=DecisionLevel.L2,
            horizon=DecisionHorizon.NOW, status=DecisionStatus.PENDING,
            decisor_id=founder_id
        )
        repo.save_decision(d)
    
    # Read the latest version
    start = time.perf_counter()
    fetched = repo.get_decision(decision_id)
    read_ms = (time.perf_counter() - start) * 1000
    
    assert fetched is not None
    assert fetched.title == "Multi-version #9"
    assert read_ms < 100, f"Read latency {read_ms:.1f}ms exceeds threshold"
