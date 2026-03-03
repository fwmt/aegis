import requests
import sys

def test_ollama():
    url = "http://host.docker.internal:11434/api/tags"
    print(f"Testing connection to: {url}")
    try:
        response = requests.get(url, timeout=5)
        print(f"Status: {response.status_code}")
        print(f"Payload: {response.text[:200]}...")
    except Exception as e:
        print(f"FAILED: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_ollama()
