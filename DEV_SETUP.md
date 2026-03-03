# Aegis OS - Developer Environment Setup

This guide will help you set up the Aegis OS development environment. We use a **Docker-First** approach to ensure a consistent environment with zero local dependencies (No need to install Python, Node.js, or Postgres manually).

## 🚀 Quick Start (Docker-First)

The easiest way to run the entire system (Frontend + API + Database) is via Docker.

### Prerequisites
1.  **Docker Desktop**: Installed and running on your machine.
2.  **LM Studio** (Optional): If you want to use local AI models.

### Launching the System
Run the following script from the project root:
```powershell
.\scripts\run_docker.ps1
```
This script will:
- Clean up any local ports (3000, 8000, 5433).
- Build and start the Database, API, and Frontend containers.
- Automatically install frontend dependencies inside the container (on first run).

### Accessing the System
- **Frontend**: [http://localhost:3000](http://localhost:3000)
- **API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Database**: `localhost:5433` (User: `postgres` | Pass: `postgres`)

---

## 🛠️ Automation Scripts

| Script | Purpose |
|--------|---------|
| `run_docker.ps1` | Starts **everything** (API + Frontend + DB) in Docker. |
| `stop_dev.ps1` | **Cleans up** and stops all Docker containers. |
| `reseed_db.ps1` | **Wipes everything** (Volumes) and starts fresh with semantic data. |
| `run_tests.ps1` | Runs all **Tests** inside the API container. |
| `simulate_lmstudio.ps1` | Executes an **AI Simulation** using local LM Studio. |
| `simulate_flow.ps1` | Executes an **AI Simulation** (Ollama/Mock). |

---

## 🤖 AI Integration (LM Studio)

To test with your local models:
1. Open **LM Studio**.
2. Start the **Local Server** (typically on port 1234).
3. Load a model (e.g., Llama 3).
4. Run `.\scripts\run_docker.ps1`.
5. Verify connectivity with `.\scripts\simulate_lmstudio.ps1`.

---

## 🧪 Troubleshooting

### Port Conflicts
The system uses:
- **3000**: Frontend
- **8000**: API
- **5433**: Database (Aegis unique port)

If you have other apps on these ports, stop them or update the `docker-compose.yml`.

### First Run Delay
On the very first run of `run_docker.ps1`, the frontend container needs to run `npm install`. This might take 1-2 minutes depending on your internet speed. Subsequent starts will be nearly instantaneous.
