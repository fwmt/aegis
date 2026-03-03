import asyncio
import uuid
from httpx import AsyncClient
import time

async def run_full_lifecycle_simulation():
    print("🚀 INITIATING FULL INSTITUTIONAL LIFECYCLE SIMULATION...")
    
    # Founder mock UUID from our backend DEV seeder
    mock_founder_id = "550e8400-e29b-41d4-a716-446655440000"
    
    async with AsyncClient(base_url="http://localhost:8000", timeout=300.0) as client:
        # Step 1: Create a Possibility
        print("\n[STEP 1] Pushing new Idea into Input Pipeline...")
        possibility_payload = {
            "title": f"Autonomous Network Resilience Layer {int(time.time())}",
            "description": "Implementing a self-healing mesh diagnostic layer to mitigate signal interference in high-latency zones.",
            "origin": "HUMAN",
            "proposed_by": mock_founder_id
        }
        res_possibility = await client.post("/decision/possibility", json=possibility_payload)
        
        if res_possibility.status_code != 200:
            print(f"❌ Failed to create possibility: {res_possibility.text}")
            return
            
        data_poss = res_possibility.json()
        poss_id = data_poss["possibility"]["id"]
        print(f"   ✅ [POSTURE] Possibility Created. ID: {poss_id}")
        
        # Step 2: Evaluate Possibility (AI Adversarial Debate)
        print("\n[STEP 2] Triggering Adversarial Debate (Generating Dossier)...")
        evaluate_payload = {
            "possibility": data_poss["possibility"],
            "active_provider": "lmstudio",
            "prompt_ref": {
                "system_prompt_id": "default",
                "version": "1.0"
            }
        }
        res_eval = await client.post("/decision/evaluate", json=evaluate_payload)
        
        if res_eval.status_code != 200:
            print(f"❌ Failed to evaluate: {res_eval.text}")
            return
            
        data_eval = res_eval.json()
        temp_decision_id = data_eval["decision"]["id"]
        dossier = data_eval.get("dossier", {})
        print(f"   ✅ [POSTURE] Adversarial synthesis complete.")
        print(f"   🧠 [INTELLIGENCE] Synthesis: {dossier.get('synthesis_summary')[:100]}...")
        
        # Step 3: Propose a Decision
        print("\n[STEP 3] Proposing formal Institutional Decision...")
        propose_payload = {
            "possibility_id": poss_id,
            "decisor_id": mock_founder_id
        }
        res_propose = await client.post("/decision/propose", json=propose_payload)
        
        if res_propose.status_code != 200:
            print(f"❌ Failed to propose: {res_propose.text}")
            return
            
        data_propose = res_propose.json()
        formal_decision_id = data_propose["decision"]["id"]
        print(f"   ✅ [POSTURE] Decision Proposed. ID: {formal_decision_id}")
        print(f"   🏛️ [GOVERNANCE] Status: {data_propose['decision']['status']}")
        
        # Step 4: Execute the Decision
        print("\n[STEP 4] Executing Institutional Mandate...")
        execute_payload = {
            "decision_id": formal_decision_id,
            "executor_id": mock_founder_id
        }
        res_execute = await client.post("/decision/execute", json=execute_payload)
        
        if res_execute.status_code != 200:
            print(f"❌ Failed to execute: {res_execute.text}")
            return
            
        data_execute = res_execute.json()
        print(f"   ✅ [POSTURE] Execution Complete.")
        print(f"   🔥 [RESULT] Final Status: {data_execute['decision']['status']}")
        
    print("\n🏁 FULL LIFECYCLE SIMULATION SUCCESSFUL.")

if __name__ == "__main__":
    asyncio.run(run_full_lifecycle_simulation())
