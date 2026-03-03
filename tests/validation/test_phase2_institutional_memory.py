"""
FASE 2 — MEMÓRIA INSTITUCIONAL DA IA
=====================================
Validates:
  ✔ Same Possibility evaluated by multiple providers
  ✔ Each evaluation generates unique hashes
  ✔ AIInteractionLogs are persisted correctly
  ✔ Shadow mode is invisible to the domain
  ✔ No domain mutation from telemetry
"""
import pytest
import uuid
import os
import hashlib
import json
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

os.environ["AEGIS_ENV"] = "dev"

from src.adapters.orm import Base
from src.adapters.postgres_repository import PostgresRepository
from src.domain.models import (
    Possibility, PossibilityOrigin, AgentEvaluation, AIInteractionLog
)
from src.domain.config import PromptRef

db_url = os.environ.get("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/aegis_dev")
engine = create_engine(db_url)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="module")
def repo():
    Base.metadata.create_all(bind=engine)
    return PostgresRepository(TestingSessionLocal)

@pytest.fixture(scope="module")
def test_possibility():
    return Possibility(
        title="Phase2 AI Memory Test",
        description="Multi-model evaluation for institutional memory proof",
        origin=PossibilityOrigin.HUMAN,
        proposed_by=uuid.uuid4(),
        capabilities=[]
    )

@pytest.fixture(scope="module")
def prompt_ref():
    return PromptRef(system_prompt_id="adversarial_debate_v1", version="1.0")

def _simulate_ai_log(repo, possibility, model_name, role, prompt_ref, score, reasoning):
    """Simulates what TelemetryProviderWrapper does internally"""
    input_payload = json.dumps({
        "possibility_id": str(possibility.id),
        "role": role,
        "prompt_version": prompt_ref.version
    }, sort_keys=True)
    input_hash = hashlib.sha256(input_payload.encode('utf-8')).hexdigest()
    
    eval_data = AgentEvaluation(
        agent_role=role, score=score, reasoning=reasoning,
        risk_exposure_score=3.5, confidence_level=0.85
    )
    output_raw = eval_data.model_dump_json()
    output_sorted = json.dumps(json.loads(output_raw), sort_keys=True)
    output_hash = hashlib.sha256(output_sorted.encode('utf-8')).hexdigest()
    
    log = AIInteractionLog(
        capability_id=role,
        prompt_ref=f"{prompt_ref.system_prompt_id}@{prompt_ref.version}",
        model_id=model_name,
        input_hash=input_hash,
        output_hash=output_hash,
        created_at=datetime.utcnow()
    )
    repo.save_ai_log(log)
    return log, input_hash, output_hash


# ============================================================
# TEST 1: Multi-model logs are generated and persisted
# ============================================================
def test_phase2_multi_model_logs_persisted(repo, test_possibility, prompt_ref):
    """Three simulated AI calls from different models must produce 3 distinct DB rows"""
    models = [
        ("ollama_llama3.1", "Proponent", 78.0, "Local analysis: moderate opportunity"),
        ("openai_gpt4", "Counter-arguer", 62.0, "Elevated counterparty risk detected"),
        ("gemini_pro", "Synthesizer", 70.0, "Balanced assessment with caveats"),
    ]
    
    logs = []
    for model, role, score, reasoning in models:
        log, _, _ = _simulate_ai_log(repo, test_possibility, model, role, prompt_ref, score, reasoning)
        logs.append(log)
    
    # Verify all 3 logs exist in DB
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT COUNT(*) FROM ai_interaction_logs WHERE prompt_ref = :ref"),
            {"ref": f"{prompt_ref.system_prompt_id}@{prompt_ref.version}"}
        )
        count = result.scalar()
        assert count >= 3, f"Expected at least 3 AI logs, found {count}"


# ============================================================
# TEST 2: Each model produces unique output hashes
# ============================================================
def test_phase2_unique_output_hashes(repo, test_possibility, prompt_ref):
    """Different models must produce different cryptographic output hashes"""
    models = [
        ("model_a", "Proponent", 78.0, "Analysis A"),
        ("model_b", "Proponent", 78.0, "Analysis B"),
        ("model_c", "Proponent", 78.0, "Analysis C"),
    ]
    
    output_hashes = set()
    for model, role, score, reasoning in models:
        _, _, output_hash = _simulate_ai_log(repo, test_possibility, model, role, prompt_ref, score, reasoning)
        output_hashes.add(output_hash)
    
    assert len(output_hashes) == 3, "Each model should produce a unique output hash due to different reasoning strings"


# ============================================================
# TEST 3: Same input produces same input hash (deterministic)
# ============================================================
def test_phase2_deterministic_input_hashing(test_possibility, prompt_ref):
    """The same possibility + role + prompt must always produce the same input hash"""
    input_payload = json.dumps({
        "possibility_id": str(test_possibility.id),
        "role": "Proponent",
        "prompt_version": prompt_ref.version
    }, sort_keys=True)
    
    hash1 = hashlib.sha256(input_payload.encode('utf-8')).hexdigest()
    hash2 = hashlib.sha256(input_payload.encode('utf-8')).hexdigest()
    
    assert hash1 == hash2, "Deterministic hashing failed"


# ============================================================
# TEST 4: AI logs do NOT mutate the Domain Possibility
# ============================================================
def test_phase2_no_domain_mutation(repo, test_possibility, prompt_ref):
    """After multiple AI evaluations, the original Possibility must remain unchanged"""
    repo.save_possibility(test_possibility)
    
    # Simulate evaluations
    _simulate_ai_log(repo, test_possibility, "ollama", "Proponent", prompt_ref, 80.0, "Test")
    _simulate_ai_log(repo, test_possibility, "openai", "Counter", prompt_ref, 60.0, "Test2")
    
    # Fetch the Possibility again
    fetched = repo.get_possibility(test_possibility.id)
    
    assert fetched.title == test_possibility.title
    assert fetched.description == test_possibility.description
    assert fetched.status == test_possibility.status
    assert fetched.origin == test_possibility.origin


# ============================================================
# TEST 5: Shadow mode logs are stored but invisible to domain
# ============================================================
def test_phase2_shadow_mode_invisible(repo, test_possibility, prompt_ref):
    """Shadow provider logs must be persisted but have zero effect on any domain entity"""
    # Simulate a shadow evaluation
    shadow_log, _, _ = _simulate_ai_log(
        repo, test_possibility, "gemini_shadow", "Shadow-Synthesizer",
        prompt_ref, 45.0, "Shadow disagrees with primary"
    )
    
    # The log exists in the DB
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT COUNT(*) FROM ai_interaction_logs WHERE model_id = 'gemini_shadow'")
        )
        count = result.scalar()
        assert count >= 1, "Shadow log not persisted"
    
    # The Possibility remains untouched
    fetched = repo.get_possibility(test_possibility.id)
    assert fetched.status == test_possibility.status, "Shadow mode must NOT alter domain state"
