from fastapi.testclient import TestClient
from src.api.main import app
from src.domain.models import CapabilityTag

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert "Anti-fragile" in response.json()["status"]

def test_evaluate_possibility_api():
    payload = {
        "active_provider": "local_stub",
        "shadow_providers": [],
        "fallback_providers": [],
        "prompt_ref": {
            "system_prompt_id": "test_prompt",
            "version": "v1.0"
        },
        "possibility": {
            "id": "123e4567-e89b-12d3-a456-426614174000",
            "title": "Build API",
            "description": "Expose engine via HTTP",
            "origin": "HUMAN",
            "proposed_by": "123e4567-e89b-12d3-a456-426614174001",
            "capabilities": ["C1"]
        }
    }
    
    response = client.post("/decision/evaluate", json=payload)
    
    # Asserts
    assert response.status_code == 200
    data = response.json()
    assert data["possibility_id"] == "123e4567-e89b-12d3-a456-426614174000"
    assert len(data["agent_evaluations"]) == 5 # The 5 adversarial agents
    
    # Ensures the fallback registry routed properly to the local_stub
    assert data["agent_evaluations"][0]["agent_role"] == "Proponent"
    assert "local stub evaluation" in data["agent_evaluations"][0]["reasoning"]
