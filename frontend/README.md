# Aegis OS Decision Cockpit 🛡️

This frontend is a **read-only mirror of the Aegis OS Domain state**. It is deliberately designed as an institutional cockpit, strictly adhering to the "Governança > Automação > IA" architecture constraint.

## Core Architectural Principles (Non-Negotiable)

1. **Zero Business Logic**: This frontend does not, and must never, infer permissions or allowed actions itself. The UI blindly executes commands via the API, relying entirely on the Backend Domain (`src/domain/`) to approve or reject them structurally.
2. **Explicit State Mirrors**: If the backend returns a `SAFE_MODE` status, it is rendered immediately as a visually dominant RED banner. It cannot be dismissed.
3. **Transparent Warnings**: Any warnings appended by the `PolicyEngine` (the `PolicySignal` array) are presented exactly as they are received. No warnings are hidden, collapsed, auto-resolved, or suppressed. 
4. **No Gamification or Prescriptive Sorting**: The Roadmap groups decisions purely by expected Horizon (`NOW` / `NEXT` / `LATER`). Sorting by inferred value or external AI priority is explicitly prohibited.

## Usage

This project utilizes Vite + React 18 + TypeScript.

```bash
npm install
npm run dev
```

### Mock Operations Setup
As this UI consumes the FastAPI endpoints built on an `InMemoryRepository` (development reference), certain UUIDs acting as the `Decisor` are hardcoded strings in `CreatePossibility.tsx` merely to satisfy Domain structural checks until real Auth flows provide the active token contexts. These ID's MUST exist in the backend DB to pass the `.propose_decision()` test successfully.

## Components Map
- `components/PolicySignalPanel.tsx`: The heart of the UI, interpreting backend advisory warnings (`WARNING_RED`, `INFO_GREEN`) seamlessly.
- `components/ActionArea.tsx`: Exposes actions (Propose, Execute) which pass parameters forward but delegate success/failure completely to backend error loops.
- `components/DossierViewer.tsx`: Read-only layout describing the immutable structure of a Decision (Contracts, Context, Risks).
