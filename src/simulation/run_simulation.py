"""
Run the 12-month institutional simulation against Postgres
and output the structured summary as JSON.
"""
import os
import json
import sys

os.environ["AEGIS_ENV"] = "dev"

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.adapters.orm import Base
from src.adapters.postgres_repository import PostgresRepository
from src.simulation.engine import InstitutionalSimulation

db_url = os.environ.get("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/aegis_dev")
engine = create_engine(db_url)
Base.metadata.create_all(bind=engine)
Session = sessionmaker(bind=engine)
repo = PostgresRepository(Session)

months = int(sys.argv[1]) if len(sys.argv) > 1 else 12
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 42

print(f"═══════════════════════════════════════════════")
print(f"  AEGIS OS — Institutional Simulation Engine")
print(f"  Months: {months} | Seed: {seed}")
print(f"═══════════════════════════════════════════════\n")

sim = InstitutionalSimulation(repo, seed=seed, months=months)
results = sim.run()
summary = sim.summary()

# Print monthly breakdown
for r in results:
    state_icon = "🔴" if r.system_state.value == "SAFE_MODE" else "🟢"
    print(f"  M{r.month:02d} {state_icon} | Poss: {r.possibilities_created} | Dec: {r.decisions_proposed} | Exec: {r.decisions_executed} | Wait: {r.decisions_waiting} | CR: {r.avg_cr:.1f} | Contracts: {r.contracts_issued}")

print(f"\n{'═' * 47}")
print(f"  SUMMARY")
print(f"{'═' * 47}")
print(f"  Total Possibilities:  {summary['total_possibilities']}")
print(f"  Total Decisions:      {summary['total_decisions_proposed']}")
print(f"  Total Executed:       {summary['total_decisions_executed']}")
print(f"  Execution Rate:       {summary['execution_rate']}%")
print(f"  Total Contracts:      {summary['total_contracts']}")
print(f"  Total AI Logs:        {summary['total_ai_logs']}")
print(f"  SAFE_MODE Months:     {summary['safe_mode_months']}")
print(f"  SAFE_MODE Periods:    {summary['safe_mode_periods']}")
print(f"{'═' * 47}\n")

# Save JSON report
report_path = os.path.join(os.path.dirname(__file__), "simulation_report.json")
with open(report_path, "w") as f:
    json.dump(summary, f, indent=2, default=str)
print(f"  Report saved to: {report_path}")
