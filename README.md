# Aegis OS — Institutional Decision & Capability Management Operating System

> **GOVERNANCE > AUTOMATION > AI**

## System Requirements

### Foundational Act
The system **cannot operate** without an explicit **FoundationalAct** — the institutional birth certificate.

- Only **ONE** FoundationalAct may exist per system instance.
- It must be created **BEFORE** any Possibility or Decision.
- It is **immutable** and **append-only**.
- Records: environment, organization, initial decisors, AI configuration, declaration.

Without a FoundationalAct, the system lifecycle is `UNINITIALIZED` and no governance actions are permitted.

### DEV vs PROD — Institutional Modes

DEV and PROD are not just environment variables — they are **institutional authorities** with enforced behavioral differences:

| Rule | DEV | PROD |
|------|-----|------|
| Auto-seed | ✅ Allowed | ❌ Forbidden |
| Mock founder | ✅ Allowed | ❌ Forbidden |
| Simulations | ✅ Allowed | ❌ Forbidden |
| Shadow AI experiments | ✅ Allowed | ⚠️ Requires institutional decision |
| Database reset | ✅ Allowed | ❌ Forbidden |
| FoundationalAct auto-generation | ✅ Auto-generated | ❌ Must be explicit |

## Authentication: Identity Only

Login provides **identity**, not authority.

- JWT contains only: `sub` (user UUID), `email`, `iat` (issued-at)
- JWT does **NOT** contain: roles, permissions, scopes, capabilities
- Authentication middleware is **non-blocking** — it injects identity when present but never rejects requests
- **All authorization is institutional** — handled exclusively by `GovernanceService` and `PolicyEngine` in the Domain layer

## Governance Model

### Users and Roles
Creating users, assigning roles, revoking roles, and status changes (ACTIVE/AWAY/INACTIVE) are **only possible via institutional decisions** — through the Possibility → Decision → DecisionContract pipeline. There are no CRUD endpoints or UI shortcuts.

### AI as Institutional Instrument
AI is an instrument with declared jurisdiction. Authority is human and institutional.

- Every AI provider MUST explicitly declare exactly ONE institutional role (`DECISION_INTELLIGENCE`, `ANALYTICAL_SIMULATION`, `OBSERVABILITY_AUDIT`, `EXPERIMENTAL_LOCAL`).
- AI authority is ALWAYS strictly `NONE`. AI is not an actor.
- All AI provider changes (adding, removing, activating, shadowing) are institutional acts requiring Possibility → Decision → DecisionContract.
- AI self-audit generates **suggestions only** — never executes.
- All AI interactions are logged in append-only AIInteractionLog.

## Frontend: Mirror, Never Authority

The frontend is a **read-only institutional mirror**:

- Displays system state without inferring permissions
- Does **not** hide or disable buttons based on auth state
- Surfaces raw Domain errors transparently
- No optimistic UI, no auto-healing, no inferred permissions

### Screens
- **Home/Timeline** — Decision roadmap with status filtering
- **Decision View** — DecisionDossier analysis and human actions
- **Dashboards** — Governance, Lifecycle, Risk analytics
- **System Status** — Read-only semaphore display (Environment, FoundationalAct, Governance, Database, API, AI Providers, Observability)

## Architecture

```
src/
├── domain/           # Immutable Pydantic models, GovernanceService, PolicyEngine
│   ├── models.py           # Core entities (User, Decision, Possibility, etc.)
│   ├── institutional.py    # FoundationalAct, SystemEnvironment, AI/User governance
│   ├── institutional_service.py  # Lifecycle gating, system status, AI self-audit
│   ├── services.py         # GovernanceService
│   └── policy_engine.py    # PolicyEngine (PolicySignals, CR)
├── use_cases/        # Pipelines (Possibility, Decision, DecisionContract)
├── adapters/         # Repository implementations (InMemory, Postgres)
├── api/              # FastAPI routers (decision, analytics, system)
├── auth/             # Identity-only JWT (sub, email, iat)
├── core/             # DecisionIntelligenceEngine (multi-agent)
├── simulation/       # 12m, 24m, stress engines
└── infrastructure/   # Observability, telemetry
```

## Running

```bash
# Backend
pip install -r requirements.txt
AEGIS_ENV=dev python -m uvicorn src.api.main:app --reload

# Frontend
cd frontend
npm install
npm run dev

# Tests
python -m pytest tests/ -v
```

## Test Suites

| Suite | Tests | Purpose |
|-------|-------|---------|
| Validation | 48 | Domain invariants, governance rules, policy signals |
| Simulation (12m) | 8 | Determinism, append-only, governance invariants |
| Simulation (24m) | 10 | Stress dimensions, SAFE_MODE, CR drift, AI transition |
| E2E Auth | 8 | Identity-only JWT, non-blocking middleware |
| Institutional | 12 | FoundationalAct, lifecycle, AI audit, system status |
| **Total** | **86** | **All passing** |
