"""
24-MONTH INSTITUTIONAL STRESS SIMULATION
==========================================
Extends the simulation framework with 7 mandatory stress dimensions:
  1. Governance saturation (increasing decision volume)
  2. Human absence and replacement (extended AWAY, INACTIVE, late-entry)
  3. Decision backlog growth (WAITING accumulation)
  4. Long-term CR drift and stabilization
  5. Accumulated PolicySignals (RED/YELLOW)
  6. SAFE_MODE triggering and recovery
  7. AI model replacement mid-cycle

Zero modifications to Domain, Use Cases, or Governance.
Deterministic, reproducible, append-only.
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
    DecisionContract, DecisionConflict, ConflictType,
    AIInteractionLog, AccessLog, ActionType, SystemState
)
from src.domain.services import GovernanceService
from src.domain.policy_engine import PolicyEngine, PolicySignal, AlertLevel


# ============================================================
# Synthetic Clock
# ============================================================

@dataclass
class StressClock:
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
# Actor Pool — Extended for Stress
# ============================================================

@dataclass
class StressActor:
    user: User
    role: RoleAssignment
    availability: List[UserStatus]  # Per-month status


def _build_stress_actors(rng: random.Random, origin: datetime, months: int) -> List[StressActor]:
    actors = []

    # ── Founder: ACTIVE, extended AWAY M7-M8, AWAY M10-M11, AWAY M15-M16 ──
    fid = uuid.UUID(int=rng.getrandbits(128))
    founder = User(id=fid, name="Stress Founder", email="founder@stress.aegis", status=UserStatus.ACTIVE, created_at=origin)
    frole = RoleAssignment(user_id=fid, role=RoleType.DECISOR, scope=RoleScope(level=ScopeLevel.HOLDING), valid_from=origin)
    f_avail = []
    for m in range(months):
        if m in [6, 7]:         # AWAY months 7-8 (extended ≥2)
            f_avail.append(UserStatus.AWAY)
        elif m in [9, 10]:      # AWAY months 10-11 (creates leadership vacuum)
            f_avail.append(UserStatus.AWAY)
        elif m in [14, 15]:     # AWAY months 15-16 (extended ≥2)
            f_avail.append(UserStatus.AWAY)
        else:
            f_avail.append(UserStatus.ACTIVE)
    actors.append(StressActor(founder, frole, f_avail))

    # ── Secondary Decisor: Unstable tenure. Joins M3, INACTIVE M10-M13, returns M14, leaves M20 ──
    sid = uuid.UUID(int=rng.getrandbits(128))
    sec = User(id=sid, name="Stress Secondary", email="secondary@stress.aegis", status=UserStatus.INACTIVE, created_at=origin)
    srole = RoleAssignment(user_id=sid, role=RoleType.DECISOR, scope=RoleScope(level=ScopeLevel.HOLDING), valid_from=origin)
    s_avail = []
    for m in range(months):
        if m < 3:
            s_avail.append(UserStatus.INACTIVE)
        elif m in [9, 10, 11, 12]:  # INACTIVE months 10-13 (leadership gap)
            s_avail.append(UserStatus.INACTIVE)
        elif m >= 20:               # Permanent departure M21+
            s_avail.append(UserStatus.INACTIVE)
        elif m in [5, 6]:           # AWAY M6-M7
            s_avail.append(UserStatus.AWAY)
        else:
            s_avail.append(UserStatus.ACTIVE)
    actors.append(StressActor(sec, srole, s_avail))

    # ── Late-Entry Decisor: Joins M14 to fill the gap ──
    lid = uuid.UUID(int=rng.getrandbits(128))
    late = User(id=lid, name="Stress Late Entry", email="late@stress.aegis", status=UserStatus.INACTIVE, created_at=origin)
    lrole = RoleAssignment(user_id=lid, role=RoleType.DECISOR, scope=RoleScope(level=ScopeLevel.HOLDING), valid_from=origin)
    l_avail = []
    for m in range(months):
        if m < 13:
            l_avail.append(UserStatus.INACTIVE)
        elif m in [18, 19]:     # Brief AWAY M19-M20
            l_avail.append(UserStatus.AWAY)
        else:
            l_avail.append(UserStatus.ACTIVE)
    actors.append(StressActor(late, lrole, l_avail))

    # ── Proposer A: Always active ──
    pa_id = uuid.UUID(int=rng.getrandbits(128))
    pa = User(id=pa_id, name="Stress Proposer A", email="propA@stress.aegis", status=UserStatus.ACTIVE, created_at=origin)
    pa_role = RoleAssignment(user_id=pa_id, role=RoleType.PROPOSER, scope=RoleScope(level=ScopeLevel.HOLDING), valid_from=origin)
    actors.append(StressActor(pa, pa_role, [UserStatus.ACTIVE] * months))

    # ── Proposer B: Active but AWAY M11-M12 ──
    pb_id = uuid.UUID(int=rng.getrandbits(128))
    pb = User(id=pb_id, name="Stress Proposer B", email="propB@stress.aegis", status=UserStatus.ACTIVE, created_at=origin)
    pb_role = RoleAssignment(user_id=pb_id, role=RoleType.PROPOSER, scope=RoleScope(level=ScopeLevel.HOLDING), valid_from=origin)
    pb_avail = [UserStatus.AWAY if m in [10, 11] else UserStatus.ACTIVE for m in range(months)]
    actors.append(StressActor(pb, pb_role, pb_avail))

    return actors


# ============================================================
# Possibility Catalog
# ============================================================

STRESS_TITLES = [
    "Fleet Expansion Phase I", "Port Infrastructure Overhaul", "Vessel Retrofit Program",
    "Maritime Safety Revision", "Fuel Efficiency Mandate", "Crew Rotation Policy",
    "Navigation Systems Upgrade", "Emissions Compliance", "Supply Chain Rerouting",
    "Insurance Portfolio Restructure", "Dry Dock Optimization", "Route Analysis Phase II",
    "Bridge Modernization", "Cargo Automation Phase I", "Hull Maintenance Acceleration",
    "Engine Overhaul Mandate", "Comms Upgrade Phase II", "Weather Routing Contract",
    "Ballast Treatment Mandate", "Emissions Monitoring V2", "Vessel Acquisition Pipeline",
    "Port Security Phase II", "Bunker Strategy Revision", "Class Renewal Acceleration",
    "Spare Parts Consolidation", "Crew Welfare Expansion", "Voyage Planning V3",
    "Charter Rate Hedging", "Fleet Analytics Platform", "Regulatory Audit Phase III",
    "Terminal Lease Negotiation", "Tugboat Fleet Renewal", "Dredging Contract Expansion",
    "Marine Insurance Arbitration", "Coastal Route Permits", "Offshore Supply Logistics",
]


# ============================================================
# Monthly Result DTO
# ============================================================

@dataclass
class StressMonthResult:
    month: int
    timestamp: datetime
    system_state: SystemState
    possibilities_created: int
    decisions_proposed: int
    decisions_executed: int
    decisions_waiting: int
    decisions_discarded: int
    contracts_issued: int
    ai_logs_created: int
    avg_cr: float
    active_model: str
    shadow_model: str
    policy_signals_red: int
    policy_signals_yellow: int
    conflicts_created: int
    backlog_size: int
    actor_statuses: Dict[str, str]


# ============================================================
# 24-MONTH STRESS ENGINE
# ============================================================

class StressSimulation:
    """
    24-month institutional stress simulation.
    Deterministic, append-only, zero domain mutation.
    """

    def __init__(self, repo, seed: int = 2025, months: int = 24):
        self.repo = repo
        self.seed = seed
        self.months = months
        self.rng = random.Random(seed)
        self.clock = StressClock(origin=datetime(2025, 1, 1))
        self.governance = GovernanceService()
        self.policy = PolicyEngine()
        self.actors = _build_stress_actors(self.rng, self.clock.origin, months)
        self.results: List[StressMonthResult] = []

        # Tracking
        self._backlog: List[uuid.UUID] = []  # Decision IDs still PENDING/WAITING
        self._all_decisions: List[uuid.UUID] = []
        self._all_conflicts: List[DecisionConflict] = []
        self._total_signals_red = 0
        self._total_signals_yellow = 0

    def _active_model(self, month: int) -> str:
        return "ollama_llama3.1" if month < 12 else "openai_gpt4"

    def _shadow_model(self, month: int) -> str:
        return "openai_gpt4" if month < 12 else "gemini_pro"

    def _persist_actors(self, month: int):
        for actor in self.actors:
            status = actor.availability[month] if month < len(actor.availability) else UserStatus.ACTIVE
            actor.user.status = status
            actor.user.created_at = self.clock.now()
            self.repo.save_user(actor.user)
            if month == 0:
                self.repo.save_role(actor.role)

    def _get_active_decisors(self) -> List[StressActor]:
        return [a for a in self.actors if a.role.role == RoleType.DECISOR and a.user.status == UserStatus.ACTIVE]

    def _get_active_proposers(self) -> List[StressActor]:
        return [a for a in self.actors if a.user.status == UserStatus.ACTIVE]

    def _possibility_count(self, month: int) -> int:
        """Increasing pressure: 1→2→3→4→5→6 saturating at 6"""
        return min(1 + month // 4, 6)

    def _generate_possibilities(self, month: int) -> List[Possibility]:
        count = self._possibility_count(month)
        proposers = self._get_active_proposers()
        if not proposers:
            return []

        possibilities = []
        for i in range(count):
            idx = (month * 6 + i) % len(STRESS_TITLES)
            proposer = proposers[self.rng.randint(0, len(proposers) - 1)]
            p = Possibility(
                title=f"[S-M{month+1}] {STRESS_TITLES[idx]}",
                description=f"Stress sim month {month+1}, iteration {i+1}. Saturation test.",
                origin=PossibilityOrigin.HUMAN,
                proposed_by=proposer.user.id,
                capabilities=[],
                created_at=self.clock.now()
            )
            self.repo.save_possibility(p)
            possibilities.append(p)
        return possibilities

    def _propose_decisions(self, possibilities: List[Possibility], month: int) -> List[Tuple[Decision, List[PolicySignal]]]:
        decisors = self._get_active_decisors()
        if not decisors:
            return []

        results = []
        # L3 probability increases over time (governance saturation)
        l3_weight = min(0.15 + month * 0.02, 0.5)

        for poss in possibilities:
            decisor = decisors[self.rng.randint(0, len(decisors) - 1)]
            roll = self.rng.random()
            if roll < l3_weight:
                level = DecisionLevel.L3
            elif roll < l3_weight + 0.35:
                level = DecisionLevel.L2
            else:
                level = DecisionLevel.L1

            horizon = DecisionHorizon.NOW if month > 10 else DecisionHorizon.LATER

            decision = Decision(
                title=f"Execute {poss.title}",
                possibility_id=poss.id,
                level=level,
                horizon=horizon,
                status=DecisionStatus.PENDING,
                decisor_id=decisor.user.id,
                created_at=self.clock.now()
            )

            roles = self.repo.get_user_roles(decisor.user.id)
            try:
                decision = self.governance.propose_decision(decisor.user, roles, decision)
            except Exception:
                decision.status = DecisionStatus.WAITING

            self.repo.save_decision(decision)
            self._all_decisions.append(decision.id)
            self._backlog.append(decision.id)

            signals = self.policy.evaluate_decision_signals(decision, poss, decisor.user, roles)
            results.append((decision, signals))

        return results

    def _process_backlog(self, month: int) -> Tuple[int, int, int]:
        """Process existing backlog: execute some, discard some, leave rest waiting"""
        executed = 0
        discarded = 0
        waiting = 0
        new_backlog = []

        for did in self._backlog:
            decision = self.repo.get_decision(did)
            if not decision:
                continue

            if decision.status == DecisionStatus.EXECUTED:
                continue  # Already resolved

            roll = self.rng.random()
            decisors = self._get_active_decisors()

            if not decisors:
                # No active decisors → stays in backlog
                waiting += 1
                new_backlog.append(did)
                continue

            if roll > 0.65:
                # Execute
                decision.status = DecisionStatus.EXECUTED
                decision.created_at = self.clock.now()
                self.repo.save_decision(decision)
                executed += 1
            elif roll < 0.08 and month > 6:
                # Discard (only after month 6, with low probability)
                decision.status = DecisionStatus.KILLED
                decision.created_at = self.clock.now()
                self.repo.save_decision(decision)
                discarded += 1
            else:
                # Remains in backlog
                waiting += 1
                new_backlog.append(did)

        self._backlog = new_backlog
        return executed, waiting, discarded

    def _generate_contracts(self, decisions: List[Tuple[Decision, List[PolicySignal]]], month: int) -> int:
        count = 0
        # CR drifts down over 24 months: 88 → ~52
        base_cr = 88.0 - (month * 1.5)

        for decision, signals in decisions:
            if decision.status in [DecisionStatus.PENDING, DecisionStatus.EXECUTED]:
                noise = self.rng.uniform(-6, 6)
                cr = max(25.0, min(100.0, base_cr + noise))

                contract = DecisionContract(
                    decision_id=decision.id,
                    intention=f"Contract for {decision.title}",
                    scope_included="Operational scope",
                    scope_excluded="Non-core activities",
                    review_clause=f"{30 + month * 3}-day review",
                    cr_proposed=round(cr + 3, 1),
                    cr_accepted=round(cr, 1),
                    human_justification=f"Stress sim approval at month {month+1}",
                    created_at=self.clock.now()
                )
                self.repo.save_contract(contract)
                count += 1
        return count

    def _generate_ai_telemetry(self, possibilities: List[Possibility], month: int) -> int:
        active = self._active_model(month)
        shadow = self._shadow_model(month)
        count = 0

        for poss in possibilities:
            for model in [active, shadow]:
                input_data = json.dumps({"possibility_id": str(poss.id), "month": month, "model": model}, sort_keys=True)
                input_hash = hashlib.sha256(input_data.encode()).hexdigest()
                output_data = json.dumps({"score": self.rng.uniform(35, 95), "month": month, "model": model}, sort_keys=True)
                output_hash = hashlib.sha256(output_data.encode()).hexdigest()

                log = AIInteractionLog(
                    capability_id=f"stress_sim_{model}",
                    prompt_ref=f"stress_prompt@v{month+1}",
                    model_id=model,
                    input_hash=input_hash,
                    output_hash=output_hash,
                    created_at=self.clock.now()
                )
                self.repo.save_ai_log(log)
                count += 1
        return count

    def _generate_conflicts(self, decisions: List[Tuple[Decision, List[PolicySignal]]], month: int) -> int:
        """Generate resource conflicts between concurrent high-level decisions"""
        count = 0
        l2_l3 = [(d, s) for d, s in decisions if d.level in [DecisionLevel.L2, DecisionLevel.L3]]

        if len(l2_l3) >= 2 and self.rng.random() > 0.5:
            d1 = l2_l3[0][0]
            d2 = l2_l3[1][0]
            conflict = DecisionConflict(
                decision_ids=[d1.id, d2.id],
                type=ConflictType.RESOURCE_CONFLICT
            )
            self._all_conflicts.append(conflict)
            count += 1

        return count

    def _count_signals(self, decisions: List[Tuple[Decision, List[PolicySignal]]]) -> Tuple[int, int]:
        red = 0
        yellow = 0
        for _, signals in decisions:
            for s in signals:
                if s.level == AlertLevel.WARNING_RED:
                    red += 1
                elif s.level == AlertLevel.WARNING_YELLOW:
                    yellow += 1
        return red, yellow

    def _generate_access_logs(self, month: int):
        for actor in self.actors:
            if actor.user.status == UserStatus.ACTIVE:
                log = AccessLog(
                    user_id=actor.user.id,
                    resource_type="analytics",
                    resource_id="/analytics/governance",
                    action=ActionType.READ,
                    timestamp=self.clock.now()
                )
                self.repo.save_access_log(log)

    def run(self) -> List[StressMonthResult]:
        for month in range(self.months):
            if month > 0:
                self.clock.advance()

            # 1. Transition actors
            self._persist_actors(month)

            # 2. System state (only consider decisors, not proposers)
            decisor_users = [a.user for a in self.actors if a.role.role == RoleType.DECISOR]
            system_state = self.governance.evaluate_system_mode(decisor_users)

            # 3. Generate possibilities (skip if SAFE_MODE)
            if system_state == SystemState.NORMAL:
                possibilities = self._generate_possibilities(month)
            else:
                possibilities = []

            # 4. Propose decisions
            decision_results = self._propose_decisions(possibilities, month)

            # 5. Process backlog
            executed, waiting, discarded = self._process_backlog(month)

            # 6. Contracts
            contracts = self._generate_contracts(decision_results, month)

            # 7. AI telemetry (both active + shadow)
            ai_count = self._generate_ai_telemetry(possibilities, month)

            # 8. Conflicts
            conflicts = self._generate_conflicts(decision_results, month)

            # 9. PolicySignals
            red, yellow = self._count_signals(decision_results)
            self._total_signals_red += red
            self._total_signals_yellow += yellow

            # 10. Access logs
            self._generate_access_logs(month)

            # 11. CR calculation
            base_cr = 88.0 - (month * 1.5)
            cr_values = [max(25, min(100, base_cr + self.rng.uniform(-6, 6))) for _ in possibilities] if possibilities else []
            avg_cr = round(sum(cr_values) / len(cr_values), 1) if cr_values else 0

            result = StressMonthResult(
                month=month + 1,
                timestamp=self.clock.now(),
                system_state=system_state,
                possibilities_created=len(possibilities),
                decisions_proposed=len(decision_results),
                decisions_executed=executed,
                decisions_waiting=waiting,
                decisions_discarded=discarded,
                contracts_issued=contracts,
                ai_logs_created=ai_count,
                avg_cr=avg_cr,
                active_model=self._active_model(month),
                shadow_model=self._shadow_model(month),
                policy_signals_red=red,
                policy_signals_yellow=yellow,
                conflicts_created=conflicts,
                backlog_size=len(self._backlog),
                actor_statuses={a.user.name: a.user.status.value for a in self.actors}
            )
            self.results.append(result)

        return self.results

    def summary(self) -> Dict:
        safe_mode_months = [r for r in self.results if r.system_state == SystemState.SAFE_MODE]
        total_decisions = sum(r.decisions_proposed for r in self.results)
        total_executed = sum(r.decisions_executed for r in self.results)
        total_waiting = sum(r.decisions_waiting for r in self.results)
        total_discarded = sum(r.decisions_discarded for r in self.results)
        cr_timeline = [(r.month, r.avg_cr) for r in self.results if r.avg_cr > 0]
        backlog_timeline = [(r.month, r.backlog_size) for r in self.results]
        signal_timeline = [(r.month, r.policy_signals_red, r.policy_signals_yellow) for r in self.results]

        return {
            "seed": self.seed,
            "months_simulated": self.months,
            "total_possibilities": sum(r.possibilities_created for r in self.results),
            "total_decisions_proposed": total_decisions,
            "total_decisions_executed": total_executed,
            "total_decisions_waiting": total_waiting,
            "total_decisions_discarded": total_discarded,
            "total_contracts": sum(r.contracts_issued for r in self.results),
            "total_ai_logs": sum(r.ai_logs_created for r in self.results),
            "total_conflicts": sum(r.conflicts_created for r in self.results),
            "total_policy_signals_red": self._total_signals_red,
            "total_policy_signals_yellow": self._total_signals_yellow,
            "safe_mode_months": len(safe_mode_months),
            "safe_mode_periods": [r.month for r in safe_mode_months],
            "cr_drift_timeline": cr_timeline,
            "backlog_growth_timeline": backlog_timeline,
            "policy_signal_timeline": signal_timeline,
            "execution_rate": round(total_executed / total_decisions * 100, 1) if total_decisions > 0 else 0,
            "ai_model_transitions": {
                "months_1_12": {"active": "ollama_llama3.1", "shadow": "openai_gpt4"},
                "months_13_24": {"active": "openai_gpt4", "shadow": "gemini_pro"},
            },
            "monthly_breakdown": [
                {
                    "month": r.month,
                    "state": r.system_state.value,
                    "possibilities": r.possibilities_created,
                    "decisions": r.decisions_proposed,
                    "executed": r.decisions_executed,
                    "waiting": r.decisions_waiting,
                    "discarded": r.decisions_discarded,
                    "contracts": r.contracts_issued,
                    "avg_cr": r.avg_cr,
                    "active_model": r.active_model,
                    "shadow_model": r.shadow_model,
                    "signals_red": r.policy_signals_red,
                    "signals_yellow": r.policy_signals_yellow,
                    "conflicts": r.conflicts_created,
                    "backlog": r.backlog_size,
                    "actors": r.actor_statuses
                }
                for r in self.results
            ]
        }
