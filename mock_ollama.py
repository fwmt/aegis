import json
from http.server import BaseHTTPRequestHandler, HTTPServer
import time
import random

class MockOllamaHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        print(f"[{time.strftime('%H:%M:%S')}] Received POST request to {self.path}")
        if self.path == "/api/generate":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            req = json.loads(post_data)
            
            prompt = req.get("prompt", "")
            print(f"   Prompt length: {len(prompt)}")
            
            # Attemp to find role in prompt
            role = "Unknown"
            # In OllamaProvider, role is passed in the "Required JSON schema" section and system_prompt
            # e.g., "agent_role": "{role}"
            import re
            match = re.search(r'"agent_role":\s*"([^"]+)"', prompt)
            if match:
                role = match.group(1)
            
            print(f"   Detected Role: {role}")
            
            # Create response based on role
            score = random.uniform(60, 95)
            if "Risk" in role:
                score = random.uniform(30, 70)
            elif "Proponent" in role:
                score = random.uniform(85, 99)
            elif "Counter" in role:
                score = random.uniform(40, 60)
                
            # Determine if this is a synthesis request (look for summarize/synthesis)
            if "synthesize" in prompt.lower() or "summarize" in prompt.lower() or "Synthesizer" in prompt:
                print("   Request type: SYNTHESIS")
                resp_payload = {
                    "synthesis_summary": "Mock: The debate highlighted key tradeoffs between speed and security.",
                    "tradeoffs_explicit": ["Speed vs Security", "Cost vs Reliability"],
                    "points_of_disagreement": ["Risk tolerance", "Implementation timeline"]
                }
            else:
                print("   Request type: EVALUATION")
                resp_payload = {
                    "agent_role": role,
                    "score": round(score, 1),
                    "technical_justification": f"Simulated reasoning for {role}. This idea has interesting merits.",
                    "risk_exposure_score": round(random.uniform(1, 8), 1),
                    "expected_lifespan_months": random.choice([12, 24, 36, 60, None]),
                    "confidence_level": round(random.uniform(0.5, 0.99), 2)
                }
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            response_data = {
                "model": req.get("model", "llama3.1"),
                "response": json.dumps(resp_payload),
                "done": True
            }
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
            print(f"   [SUCCESS] Responded with {resp_payload.get('agent_role', 'Synthesis')}")
        else:
            print(f"   [ERROR] Path {self.path} not supported.")
            self.send_response(404)
            self.end_headers()

def run(server_class=HTTPServer, handler_class=MockOllamaHandler, port=11434):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f'Starting mock ollama on port {port}...')
    httpd.serve_forever()

if __name__ == '__main__':
    run()
