"""
INSTITUTIONAL SIMULATION ENGINE
================================
Deterministic 12-month simulation of organizational behavior.
Uses ONLY existing Domain models and Repository methods.
Zero modifications to Domain, Use Cases, or PolicyEngine.

Usage:
    python -m src.simulation.engine --months 12 --seed 42
"""
import uuid
import hashlib
import json
import random
import os
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional

from src.domain.models import (
    User, RoleAssignment, RoleType, ScopeLevel, RoleScope, UserStatus,
    Possibility, PossibilityOrigin, PossibilityStatus,
    Decision, DecisionLevel, DecisionHorizon, DecisionStatus,
    DecisionContract, AIInteractionLog, AccessLog, ActionType,
    SystemState
)
from src.domain.services import GovernanceService
from src.domain.policy_engine import PolicyEngine


# ============================================================
# Synthetic Clock (Logical Time)
# ============================================================

@dataclass
class SyntheticClock:
    """Logical clock advancing in 30-day windows"""
    origin: datetime
    current: datetime = field(init=False)
    month: int = 0

    def __post_init__(self):
        self.current = self.origin

    def advance(self) -> datetime:
        self.month += 1
        self.current = self.origin + timedelta(days=30 * self.month)
        return self.current

    def now(self) -> datetime:
        return self.current


# ============================================================
# Actor Pool (Deterministic)
# ============================================================

@dataclass
class SimulatedActor:
    user: User
    role: RoleAssignment
    availability_pattern: List[UserStatus]  # Status per month


def _create_actor_pool(rng: random.Random, clock: SyntheticClock, months: int) -> List[SimulatedActor]:
    """Generate a deterministic pool of organizational actors"""
    actors = []

    # Founder — always present, occasional AWAY
    founder_id = uuid.UUID(int=rng.getrandbits(128))
    founder = User(id=founder_id, name="Sim Founder", email="founder@sim.aegis", status=UserStatus.ACTIVE, created_at=clock.origin)
    founder_role = RoleAssignment(user_id=founder_id, role=RoleType.DECISOR, scope=RoleScope(level=ScopeLevel.HOLDING), valid_from=clock.origin)
    founder_pattern = []
    for m in range(months):
        if m in [3, 7]:  # AWAY in months 4 and 8
            founder_pattern.append(UserStatus.AWAY)
        else:
            founder_pattern.append(UserStatus.ACTIVE)
    actors.append(SimulatedActor(founder, founder_role, founder_pattern))

    # Secondary Decisor — joins month 2, goes INACTIVE month 10
    sec_id = uuid.UUID(int=rng.getrandbits(128))
    sec = User(id=sec_id, name="Sim Secondary Decisor", email="secondary@sim.aegis", status=UserStatus.INACTIVE, created_at=clock.origin)
    sec_role = RoleAssignment(user_id=sec_id, role=RoleType.DECISOR, scope=RoleScope(level=ScopeLevel.HOLDING), valid_from=clock.origin)
    sec_pattern = []
    for m in range(months):
        if m < 2:
            sec_pattern.append(UserStatus.INACTIVE)
        elif m >= 10:
            sec_pattern.append(UserStatus.INACTIVE)
        elif m == 6:
            sec_pattern.append(UserStatus.AWAY)
        else:
            sec_pattern.append(UserStatus.ACTIVE)
    actors.append(SimulatedActor(sec, sec_role, sec_pattern))

    # Proposer — always active, never decides
    prop_id = uuid.UUID(int=rng.getrandbits(128))
    prop = User(id=prop_id, name="Sim Proposer", email="proposer@sim.aegis", status=UserStatus.ACTIVE, created_at=clock.origin)
    prop_role = RoleAssignment(user_id=prop_id, role=RoleType.PROPOSER, scope=RoleScope(level=ScopeLevel.HOLDING), valid_from=clock.origin)
    prop_pattern = [UserStatus.ACTIVE] * months
    actors.append(SimulatedActor(prop, prop_role, prop_pattern))

    return actors


# ============================================================
# Monthly Event Generator (Deterministic)
# ============================================================

POSSIBILITY_TITLES = [
    "Fleet Expansion Program", "Port Infrastructure Upgrade", "Vessel Retrofit Project",
    "Maritime Safety Overhaul", "Fuel Efficiency Initiative", "Crew Training Program",
    "Digital Navigation System", "Environmental Compliance", "Supply Chain Optimization",
    "Insurance Policy Renewal", "Dry Dock Scheduling", "Route Optimization Study",
    "Bridge Equipment Modernization", "Cargo Handling Automation", "Hull Maintenance Contract",
    "Engine Overhaul Program", "Communication Systems Upgrade", "Weather Routing Service",
    "Ballast Water Treatment", "Emissions Monitoring System", "Vessel Acquisition Analysis",
    "Port Security Enhancement", "Bunker Procurement Strategy", "Class Renewal Planning",
    "Spare Parts Inventory", "Crew Welfare Program", "Voyage Planning Software",
    "Charter Rate Modeling", "Fleet Performance Analytics", "Regulatory Compliance Audit",
]


@dataclass
class MonthResult:
    month: int
    timestamp: datetime
    system_state: SystemState
    possibilities_created: int
    decisions_proposed: int
    decisions_executed: int
    decisions_waiting: int
    contracts_issued: int
    ai_logs_created: int
    avg_cr: float
    actor_statuses: Dict[str, str]


# ============================================================
# SIMULATION ENGINE
# ============================================================

class InstitutionalSimulation:
    """
    Deterministic 12-month institutional simulation.
    Uses existing Domain models and repository methods ONLY.
    No domain, use case, or governance modifications.
    """

    def __init__(self, repo, seed: int = 42, months: int = 12):
        self.repo = repo
        self.seed = seed
        self.months = months
        self.rng = random.Random(seed)
        self.clock = SyntheticClock(origin=datetime(2025, 1, 1))
        self.governance = GovernanceService()
        self.policy = PolicyEngine()
        self.actors = _create_actor_pool(self.rng, self.clock, months)
        self.results: List[MonthResult] = []

        # Track all created entities for summary
        self._all_decisions: List[uuid.UUID] = []
        self._all_possibilities: List[uuid.UUID] = []

    def _persist_actors(self, month: int):
        """Save actor state transitions (append-only)"""
        for actor in self.actors:
            status = actor.availability_pattern[month] if month < len(actor.availability_pattern) else UserStatus.ACTIVE
            actor.user.status = status
            actor.user.created_at = self.clock.now()
            self.repo.save_user(actor.user)
            if month == 0:
                self.repo.save_role(actor.role)

    def _get_decisors(self) -> List[SimulatedActor]:
        return [a for a in self.actors if a.role.role == RoleType.DECISOR and a.user.status == UserStatus.ACTIVE]

    def _get_proposers(self) -> List[SimulatedActor]:
        return [a for a in self.actors if a.user.status == UserStatus.ACTIVE]

    def _generate_possibilities(self, month: int) -> List[Possibility]:
        """Create 1-4 possibilities per month, growing over time"""
        count = min(1 + month // 3, 4)
        possibilities = []
        proposers = self._get_proposers()
        if not proposers:
            return possibilities

        for i in range(count):
            title_idx = (month * 4 + i) % len(POSSIBILITY_TITLES)
            proposer = proposers[self.rng.randint(0, len(proposers) - 1)]
            p = Possibility(
                title=f"[M{month+1}] {POSSIBILITY_TITLES[title_idx]}",
                description=f"Simulated possibility for month {month+1}, iteration {i+1}",
                origin=PossibilityOrigin.HUMAN,
                proposed_by=proposer.user.id,
                capabilities=[],
                created_at=self.clock.now()
            )
            self.repo.save_possibility(p)
            possibilities.append(p)
            self._all_possibilities.append(p.id)
        return possibilities

    def _propose_decisions(self, possibilities: List[Possibility], month: int) -> List[Tuple[Decision, List]]:
        """Propose decisions from possibilities using governance rules"""
        decisors = self._get_decisors()
        if not decisors:
            return []

        results = []
        levels = [DecisionLevel.L1, DecisionLevel.L1, DecisionLevel.L2, DecisionLevel.L3]

        for i, poss in enumerate(possibilities):
            decisor = decisors[self.rng.randint(0, len(decisors) - 1)]
            level = levels[self.rng.randint(0, len(levels) - 1)]
            horizon = DecisionHorizon.NOW if month > 6 else DecisionHorizon.LATER

            decision = Decision(
                title=f"Execute {poss.title}",
                possibility_id=poss.id,
                level=level,
                horizon=horizon,
                status=DecisionStatus.PENDING,
                decisor_id=decisor.user.id,
                created_at=self.clock.now()
            )

            # Apply governance rules
            roles = self.repo.get_user_roles(decisor.user.id)
            try:
                decision = self.governance.propose_decision(decisor.user, roles, decision)
            except Exception:
                decision.status = DecisionStatus.WAITING

            self.repo.save_decision(decision)
            self._all_decisions.append(decision.id)

            # PolicySignals
            signals = self.policy.evaluate_decision_signals(decision, poss, decisor.user, roles)
            results.append((decision, signals))

        return results

    def _generate_contracts(self, decisions: List[Tuple[Decision, List]], month: int) -> int:
        """Generate contracts for decisions with CR drift"""
        count = 0
        base_cr = 85.0 - (month * 1.5)  # Natural drift: 85 → ~67 over 12 months

        for decision, signals in decisions:
            if decision.status in [DecisionStatus.PENDING, DecisionStatus.EXECUTED]:
                noise = self.rng.uniform(-5, 5)
                cr = max(30.0, min(100.0, base_cr + noise))

                contract = DecisionContract(
                    decision_id=decision.id,
                    intention=f"Contract for {decision.title}",
                    scope_included="Operational scope",
                    scope_excluded="Non-core activities",
                    review_clause=f"{30 + month * 5}-day review",
                    cr_proposed=round(cr + 2, 1),
                    cr_accepted=round(cr, 1),
                    human_justification=f"Simulated approval at month {month+1}",
                    created_at=self.clock.now()
                )
                self.repo.save_contract(contract)
                count += 1
        return count

    def _execute_subset(self, decisions: List[Tuple[Decision, List]], month: int) -> Tuple[int, int]:
        """Execute a fraction of pending decisions"""
        executed = 0
        waiting = 0

        for decision, signals in decisions:
            roll = self.rng.random()
            if decision.status == DecisionStatus.PENDING and roll > 0.4:
                decision.status = DecisionStatus.EXECUTED
                decision.created_at = self.clock.now()
                self.repo.save_decision(decision)
                executed += 1
            elif decision.status == DecisionStatus.WAITING:
                waiting += 1

        return executed, waiting

    def _generate_ai_telemetry(self, possibilities: List[Possibility], month: int) -> int:
        """Simulate AI interaction logs"""
        models = ["ollama_llama3.1", "openai_gpt4", "gemini_pro"]
        count = 0

        for poss in possibilities:
            model = models[self.rng.randint(0, len(models) - 1)]
            input_data = json.dumps({"possibility_id": str(poss.id), "month": month}, sort_keys=True)
            input_hash = hashlib.sha256(input_data.encode()).hexdigest()
            output_data = json.dumps({"score": self.rng.uniform(40, 95), "month": month}, sort_keys=True)
            output_hash = hashlib.sha256(output_data.encode()).hexdigest()

            log = AIInteractionLog(
                capability_id="simulation",
                prompt_ref=f"sim_prompt@v{month+1}",
                model_id=model,
                input_hash=input_hash,
                output_hash=output_hash,
                created_at=self.clock.now()
            )
            self.repo.save_ai_log(log)
            count += 1
        return count

    def _generate_access_logs(self, month: int):
        """Simulate access log entries"""
        for actor in self.actors:
            if actor.user.status == UserStatus.ACTIVE:
                log = AccessLog(
                    user_id=actor.user.id,
                    resource_type="decision",
                    resource_id=f"/decision/system/mode",
                    action=ActionType.READ,
                    timestamp=self.clock.now()
                )
                self.repo.save_access_log(log)

    def run(self) -> List[MonthResult]:
        """Execute the full simulation"""
        for month in range(self.months):
            if month > 0:
                self.clock.advance()

            # 1. Transition actor states
            self._persist_actors(month)

            # 2. Evaluate system state
            all_users = [a.user for a in self.actors]
            system_state = self.governance.evaluate_system_mode(all_users)

            # 3. Generate possibilities (skip if SAFE_MODE)
            if system_state == SystemState.NORMAL:
                possibilities = self._generate_possibilities(month)
            else:
                possibilities = []

            # 4. Propose decisions
            decision_results = self._propose_decisions(possibilities, month)

            # 5. Generate contracts
            contracts = self._generate_contracts(decision_results, month)

            # 6. Execute subset
            executed, waiting = self._execute_subset(decision_results, month)

            # 7. AI telemetry
            ai_count = self._generate_ai_telemetry(possibilities, month)

            # 8. Access logs
            self._generate_access_logs(month)

            # 9. Calculate avg CR
            cr_values = []
            for d, _ in decision_results:
                cr_values.append(85.0 - month * 1.5 + self.rng.uniform(-5, 5))
            avg_cr = sum(cr_values) / len(cr_values) if cr_values else 0

            result = MonthResult(
                month=month + 1,
                timestamp=self.clock.now(),
                system_state=system_state,
                possibilities_created=len(possibilities),
                decisions_proposed=len(decision_results),
                decisions_executed=executed,
                decisions_waiting=waiting,
                contracts_issued=contracts,
                ai_logs_created=ai_count,
                avg_cr=round(avg_cr, 1),
                actor_statuses={a.user.name: a.user.status.value for a in self.actors}
            )
            self.results.append(result)

        return self.results

    def summary(self) -> Dict:
        """Generate structured summary of the simulation"""
        safe_mode_months = [r for r in self.results if r.system_state == SystemState.SAFE_MODE]
        total_decisions = sum(r.decisions_proposed for r in self.results)
        total_executed = sum(r.decisions_executed for r in self.results)
        total_waiting = sum(r.decisions_waiting for r in self.results)
        cr_timeline = [(r.month, r.avg_cr) for r in self.results if r.avg_cr > 0]

        return {
            "seed": self.seed,
            "months_simulated": self.months,
            "total_possibilities": sum(r.possibilities_created for r in self.results),
            "total_decisions_proposed": total_decisions,
            "total_decisions_executed": total_executed,
            "total_decisions_waiting": total_waiting,
            "total_contracts": sum(r.contracts_issued for r in self.results),
            "total_ai_logs": sum(r.ai_logs_created for r in self.results),
            "safe_mode_months": len(safe_mode_months),
            "safe_mode_periods": [r.month for r in safe_mode_months],
            "cr_drift_timeline": cr_timeline,
            "execution_rate": round(total_executed / total_decisions * 100, 1) if total_decisions > 0 else 0,
            "monthly_breakdown": [
                {
                    "month": r.month,
                    "state": r.system_state.value,
                    "possibilities": r.possibilities_created,
                    "decisions": r.decisions_proposed,
                    "executed": r.decisions_executed,
                    "waiting": r.decisions_waiting,
                    "contracts": r.contracts_issued,
                    "avg_cr": r.avg_cr,
                    "actors": r.actor_statuses
                }
                for r in self.results
            ]
        }
