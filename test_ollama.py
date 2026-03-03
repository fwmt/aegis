import urllib.request
import json
import uuid

url = "http://localhost:8000/decision/evaluate"

payload = {
  "active_provider": "ollama",
  "shadow_providers": [],
  "fallback_providers": [],
  "prompt_ref": {
    "system_prompt_id": "aegis_eval_01",
    "version": "1.0.0"
  },
  "possibility": {
    "id": str(uuid.uuid4()),
    "title": "Abolish remote work policy",
    "description": "Force all employees to come to the office 5 days a week.",
    "origin": "HUMAN",
    "proposed_by": "550e8400-e29b-41d4-a716-446655440000",
    "capabilities": ["C1"],
    "status": "DRAFT",
    "created_at": "2026-02-25T15:00:00Z"
  }
}

print(f"Sending Request to {url}...")
print(f"Using Provider: {payload['active_provider']}")

try:
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as response:
        print(f"Status Code: {response.getcode()}")
        print(json.dumps(json.loads(response.read().decode('utf-8')), indent=2))
except Exception as e:
    print(f"Error: {e}")
