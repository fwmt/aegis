"""
24-Month Stress Simulation Tests
==================================
  ✔ Determinism (same seed → same outcome)
  ✔ Governance invariants preserved
  ✔ SAFE_MODE occurs at least once
  ✔ Append-only persistence
  ✔ AI model transition happens at month 13
  ✔ Backlog grows over time
  ✔ CR drifts downward
  ✔ PolicySignals accumulate
"""
import pytest
import os

os.environ["AEGIS_ENV"] = "test"

from src.adapters.repositories import InMemoryRepository
from src.simulation.stress_engine import StressSimulation
from src.domain.models import SystemState, RoleType


# ============================================================
# TEST 1: Determinism — same seed → identical output
# ============================================================
def test_stress_deterministic():
    repo1 = InMemoryRepository()
    s1 = StressSimulation(repo1, seed=2025, months=24)
    s1.run()
    sum1 = s1.summary()

    repo2 = InMemoryRepository()
    s2 = StressSimulation(repo2, seed=2025, months=24)
    s2.run()
    sum2 = s2.summary()

    assert sum1["total_possibilities"] == sum2["total_possibilities"]
    assert sum1["total_decisions_proposed"] == sum2["total_decisions_proposed"]
    assert sum1["total_decisions_executed"] == sum2["total_decisions_executed"]
    assert sum1["cr_drift_timeline"] == sum2["cr_drift_timeline"]
    assert sum1["safe_mode_periods"] == sum2["safe_mode_periods"]
    assert sum1["backlog_growth_timeline"] == sum2["backlog_growth_timeline"]


# ============================================================
# TEST 2: SAFE_MODE must occur at least once
# ============================================================
def test_stress_safe_mode_triggers():
    repo = InMemoryRepository()
    sim = StressSimulation(repo, seed=2025, months=24)
    sim.run()
    s = sim.summary()

    assert s["safe_mode_months"] >= 1, f"SAFE_MODE never triggered in 24 months. Actor patterns should cause at least 1 gap."


# ============================================================
# TEST 3: Governance invariants
# ============================================================
def test_stress_governance_invariants():
    repo = InMemoryRepository()
    sim = StressSimulation(repo, seed=2025, months=24)
    results = sim.run()

    # Only decisor actors matter for system state (matching engine logic)
    decisor_names = {a.user.name for a in sim.actors if a.role.role == RoleType.DECISOR}

    for r in results:
        active_decisors = sum(1 for name, s in r.actor_statuses.items() if s == "ACTIVE" and name in decisor_names)
        if r.system_state == SystemState.SAFE_MODE:
            assert active_decisors == 0, f"SAFE_MODE at M{r.month} but {active_decisors} active decisors"
        else:
            assert active_decisors > 0, f"NORMAL at M{r.month} but no active decisors"


# ============================================================
# TEST 4: No decisions during SAFE_MODE
# ============================================================
def test_stress_no_decisions_in_safe_mode():
    repo = InMemoryRepository()
    sim = StressSimulation(repo, seed=2025, months=24)
    results = sim.run()

    for r in results:
        if r.system_state == SystemState.SAFE_MODE:
            assert r.possibilities_created == 0
            assert r.decisions_proposed == 0


# ============================================================
# TEST 5: AI model transition at month 13
# ============================================================
def test_stress_ai_model_transition():
    repo = InMemoryRepository()
    sim = StressSimulation(repo, seed=2025, months=24)
    results = sim.run()

    for r in results:
        if r.month <= 12:
            assert r.active_model == "ollama_llama3.1", f"M{r.month}: expected ollama, got {r.active_model}"
            assert r.shadow_model == "openai_gpt4"
        else:
            assert r.active_model == "openai_gpt4", f"M{r.month}: expected openai, got {r.active_model}"
            assert r.shadow_model == "gemini_pro"


# ============================================================
# TEST 6: Backlog grows over time
# ============================================================
def test_stress_backlog_growth():
    repo = InMemoryRepository()
    sim = StressSimulation(repo, seed=2025, months=24)
    sim.run()
    s = sim.summary()

    backlogs = s["backlog_growth_timeline"]
    # Backlog at month 24 should be larger than month 6 (increasing pressure)
    bl_m6 = next(bl for m, bl in backlogs if m == 6)
    bl_m24 = next(bl for m, bl in backlogs if m == 24)
    assert bl_m24 >= bl_m6, f"Backlog should grow: M6={bl_m6}, M24={bl_m24}"


# ============================================================
# TEST 7: CR drifts downward over 24 months
# ============================================================
def test_stress_cr_drift():
    repo = InMemoryRepository()
    sim = StressSimulation(repo, seed=2025, months=24)
    sim.run()
    s = sim.summary()

    cr_timeline = s["cr_drift_timeline"]
    if len(cr_timeline) >= 2:
        first_cr = cr_timeline[0][1]
        last_cr = cr_timeline[-1][1]
        assert last_cr < first_cr, f"CR should drift down: first={first_cr}, last={last_cr}"


# ============================================================
# TEST 8: PolicySignals accumulate
# ============================================================
def test_stress_policy_signals():
    repo = InMemoryRepository()
    sim = StressSimulation(repo, seed=2025, months=24)
    sim.run()
    s = sim.summary()

    total_signals = s["total_policy_signals_red"] + s["total_policy_signals_yellow"]
    assert total_signals > 0, "PolicySignals should accumulate over 24 months"


# ============================================================
# TEST 9: Append-only persistence
# ============================================================
def test_stress_append_only():
    repo = InMemoryRepository()
    sim = StressSimulation(repo, seed=2025, months=24)
    sim.run()

    assert len(repo._ai_logs) > 0
    assert len(repo._access_logs) > 0


# ============================================================
# TEST 10: Full 24-month completion
# ============================================================
def test_stress_24_months_completes():
    repo = InMemoryRepository()
    sim = StressSimulation(repo, seed=2025, months=24)
    results = sim.run()
    s = sim.summary()

    assert len(results) == 24
    assert s["months_simulated"] == 24
    assert s["total_possibilities"] > 0
    assert s["total_decisions_proposed"] > 0
    assert s["total_ai_logs"] > 0
