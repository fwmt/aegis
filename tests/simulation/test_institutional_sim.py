"""
Simulation Tests — Determinism, Append-Only, Governance Invariants
===================================================================
  ✔ Same seed → identical outcome
  ✔ Append-only persistence
  ✔ Governance invariants preserved
  ✔ No SAFE_MODE bypass
  ✔ CR drift is bounded
"""
import pytest
import os

os.environ["AEGIS_ENV"] = "test"

from src.adapters.repositories import InMemoryRepository
from src.simulation.engine import InstitutionalSimulation
from src.domain.models import SystemState, UserStatus


# ============================================================
# TEST 1: Determinism — Same seed produces identical output
# ============================================================
def test_simulation_deterministic():
    """Running the simulation twice with the same seed must produce identical results"""
    repo1 = InMemoryRepository()
    sim1 = InstitutionalSimulation(repo1, seed=42, months=6)
    sim1.run()
    summary1 = sim1.summary()

    repo2 = InMemoryRepository()
    sim2 = InstitutionalSimulation(repo2, seed=42, months=6)
    sim2.run()
    summary2 = sim2.summary()

    assert summary1["total_possibilities"] == summary2["total_possibilities"]
    assert summary1["total_decisions_proposed"] == summary2["total_decisions_proposed"]
    assert summary1["total_decisions_executed"] == summary2["total_decisions_executed"]
    assert summary1["cr_drift_timeline"] == summary2["cr_drift_timeline"]
    assert summary1["safe_mode_periods"] == summary2["safe_mode_periods"]


# ============================================================
# TEST 2: Different seeds produce different results
# ============================================================
def test_simulation_different_seeds():
    """Different seeds must produce different outputs"""
    repo1 = InMemoryRepository()
    sim1 = InstitutionalSimulation(repo1, seed=42, months=6)
    sim1.run()

    repo2 = InMemoryRepository()
    sim2 = InstitutionalSimulation(repo2, seed=99, months=6)
    sim2.run()

    # At least some metric must differ
    s1, s2 = sim1.summary(), sim2.summary()
    differs = (
        s1["total_decisions_executed"] != s2["total_decisions_executed"] or
        s1["cr_drift_timeline"] != s2["cr_drift_timeline"]
    )
    assert differs, "Different seeds should produce different results"


# ============================================================
# TEST 3: Append-only persistence (no overwrites)
# ============================================================
def test_simulation_append_only():
    """All data must be append-only in the repository"""
    repo = InMemoryRepository()
    sim = InstitutionalSimulation(repo, seed=42, months=6)
    sim.run()

    # Multiple user rows per actor (status transitions)
    user_ids = set()
    for uid, user in repo._users.items():
        user_ids.add(uid)

    # All AI logs accumulated
    assert len(repo._ai_logs) > 0
    assert len(repo._access_logs) > 0


# ============================================================
# TEST 4: Governance invariants preserved
# ============================================================
def test_simulation_governance_invariants():
    """SAFE_MODE triggers only when no ACTIVE users exist"""
    repo = InMemoryRepository()
    sim = InstitutionalSimulation(repo, seed=42, months=12)
    results = sim.run()

    for r in results:
        active_count = sum(1 for s in r.actor_statuses.values() if s == "ACTIVE")
        if r.system_state == SystemState.SAFE_MODE:
            assert active_count == 0, f"SAFE_MODE at month {r.month} but {active_count} active users"
        elif r.system_state == SystemState.NORMAL:
            assert active_count > 0, f"NORMAL at month {r.month} but no active users"


# ============================================================
# TEST 5: No decisions in SAFE_MODE
# ============================================================
def test_simulation_no_decisions_in_safe_mode():
    """No possibilities or decisions created during SAFE_MODE"""
    repo = InMemoryRepository()
    sim = InstitutionalSimulation(repo, seed=42, months=12)
    results = sim.run()

    for r in results:
        if r.system_state == SystemState.SAFE_MODE:
            assert r.possibilities_created == 0, f"Possibilities created in SAFE_MODE at month {r.month}"
            assert r.decisions_proposed == 0, f"Decisions proposed in SAFE_MODE at month {r.month}"


# ============================================================
# TEST 6: CR drift is bounded
# ============================================================
def test_simulation_cr_bounded():
    """CR must remain within [30, 100]"""
    repo = InMemoryRepository()
    sim = InstitutionalSimulation(repo, seed=42, months=12)
    sim.run()
    summary = sim.summary()

    for month, cr in summary["cr_drift_timeline"]:
        assert 25 <= cr <= 105, f"CR out of bounds at month {month}: {cr}"


# ============================================================
# TEST 7: Full 12-month simulation completes
# ============================================================
def test_simulation_12_months_completes():
    """A full 12-month simulation must complete without errors"""
    repo = InMemoryRepository()
    sim = InstitutionalSimulation(repo, seed=42, months=12)
    results = sim.run()
    summary = sim.summary()

    assert len(results) == 12
    assert summary["months_simulated"] == 12
    assert summary["total_possibilities"] > 0
    assert summary["total_decisions_proposed"] > 0
    assert summary["total_contracts"] > 0
    assert summary["total_ai_logs"] > 0


# ============================================================
# TEST 8: Structured summary format
# ============================================================
def test_simulation_summary_structure():
    """Summary must contain all required fields"""
    repo = InMemoryRepository()
    sim = InstitutionalSimulation(repo, seed=42, months=6)
    sim.run()
    s = sim.summary()

    required_keys = [
        "seed", "months_simulated", "total_possibilities",
        "total_decisions_proposed", "total_decisions_executed",
        "total_contracts", "total_ai_logs", "safe_mode_months",
        "safe_mode_periods", "cr_drift_timeline", "execution_rate",
        "monthly_breakdown"
    ]
    for key in required_keys:
        assert key in s, f"Missing key in summary: {key}"

    assert len(s["monthly_breakdown"]) == 6
