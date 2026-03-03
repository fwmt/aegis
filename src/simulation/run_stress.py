"""
Run the 24-month stress simulation against Postgres.
"""
import os
import json
import sys

os.environ["AEGIS_ENV"] = "dev"

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.adapters.orm import Base
from src.adapters.postgres_repository import PostgresRepository
from src.simulation.stress_engine import StressSimulation

db_url = os.environ.get("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/aegis_dev")
engine = create_engine(db_url)
Base.metadata.create_all(bind=engine)
Session = sessionmaker(bind=engine)
repo = PostgresRepository(Session)

months = int(sys.argv[1]) if len(sys.argv) > 1 else 24
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 2025

print(f"{'═' * 60}")
print(f"  AEGIS OS — 24-Month Institutional Stress Simulation")
print(f"  Months: {months} | Seed: {seed}")
print(f"{'═' * 60}\n")

sim = StressSimulation(repo, seed=seed, months=months)
results = sim.run()
summary = sim.summary()

for r in results:
    state = "🔴" if r.system_state.value == "SAFE_MODE" else "🟢"
    model_tag = f"[{r.active_model.split('_')[0][:3]}]"
    print(f"  M{r.month:02d} {state} {model_tag} | P:{r.possibilities_created} D:{r.decisions_proposed} X:{r.decisions_executed} W:{r.decisions_waiting} K:{r.decisions_discarded} | CR:{r.avg_cr:5.1f} | BL:{r.backlog_size} | 🔴{r.policy_signals_red} 🟡{r.policy_signals_yellow} | C:{r.conflicts_created}")

print(f"\n{'═' * 60}")
print(f"  SUMMARY")
print(f"{'═' * 60}")
print(f"  Total Possibilities:    {summary['total_possibilities']}")
print(f"  Total Decisions:        {summary['total_decisions_proposed']}")
print(f"  Total Executed:         {summary['total_decisions_executed']}")
print(f"  Total Waiting:          {summary['total_decisions_waiting']}")
print(f"  Total Discarded:        {summary['total_decisions_discarded']}")
print(f"  Execution Rate:         {summary['execution_rate']}%")
print(f"  Total Contracts:        {summary['total_contracts']}")
print(f"  Total AI Logs:          {summary['total_ai_logs']}")
print(f"  Total Conflicts:        {summary['total_conflicts']}")
print(f"  PolicySignals RED:      {summary['total_policy_signals_red']}")
print(f"  PolicySignals YELLOW:   {summary['total_policy_signals_yellow']}")
print(f"  SAFE_MODE Months:       {summary['safe_mode_months']}")
print(f"  SAFE_MODE Periods:      {summary['safe_mode_periods']}")
print(f"  AI Model Transitions:   M1-12: {summary['ai_model_transitions']['months_1_12']['active']} → M13-24: {summary['ai_model_transitions']['months_13_24']['active']}")
print(f"{'═' * 60}\n")

report_path = os.path.join(os.path.dirname(__file__), "simulation_report_24m.json")
with open(report_path, "w") as f:
    json.dump(summary, f, indent=2, default=str)
print(f"  Report saved to: {report_path}")
