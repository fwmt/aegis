import asyncio
import uuid
from httpx import AsyncClient
import os

async def run_lmstudio_simulation():
    print("Initiating LM Studio AI Flow Simulation...")
    
    # Founder mock UUID from our backend DEV seeder
    mock_founder_id = "550e8400-e29b-41d4-a716-446655440000"
    
    async with AsyncClient(base_url="http://localhost:8000", timeout=300.0) as client:
        # Step 1: Create a Possibility
        print("\n1. Pushing new Idea into Input Pipeline...")
        possibility_payload = {
            "title": "Quantum-Secure Data Vault",
            "description": "Implementation of lattice-based cryptography for institutional cold storage. High complexity, critical security requirement.",
            "origin": "HUMAN",
            "proposed_by": mock_founder_id
        }
        res_possibility = await client.post("/decision/possibility", json=possibility_payload)
        
        if res_possibility.status_code != 200:
            print(f"Failed to create possibility: {res_possibility.text}")
            return
            
        data_poss = res_possibility.json()
        poss_id = data_poss["possibility"]["id"]
        print(f"   [SUCCESS] Possibility Created. ID: {poss_id}")
        
        # Evaluate Possibility using LM Studio
        print("\n2. Evaluating Possibility using LM STUDIO (Local Intelligence)...")
        evaluate_payload = {
            "possibility": data_poss["possibility"],
            "active_provider": "lmstudio", # Explicitly request LM Studio
            "prompt_ref": {
                "system_prompt_id": "default",
                "version": "1.0"
            }
        }
        res_eval = await client.post("/decision/evaluate", json=evaluate_payload)
        
        if res_eval.status_code != 200:
            print(f"Failed to evaluate: {res_eval.text}")
            return
            
        data_eval = res_eval.json()
        dossier = data_eval.get("dossier", {})
        print(f"   [SUCCESS] AI Dossier Generated via LM Studio.")
        print(f"   Synthesis: {dossier.get('synthesis_summary')}")
        
    print("\nSimulation complete.")

if __name__ == "__main__":
    asyncio.run(run_lmstudio_simulation())
