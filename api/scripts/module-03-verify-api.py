import sys
import os
import json
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.main import app

def main():
    client = TestClient(app)
    
    print("--- TEST 1: POST /links (Valid) ---")
    res = client.post("/links", json={"long_url": "https://example.com"})
    print("STATUS:", res.status_code)
    print("RESPONSE:", json.dumps(res.json(), indent=2))
    assert res.status_code == 201
    code = res.json()["code"]

    print("\n--- TEST 2: GET /r/{code} (Redirect) ---")
    res_red = client.get(f"/r/{code}", follow_redirects=False)
    print("STATUS:", res_red.status_code)
    print("LOCATION:", res_red.headers.get("location"))
    assert res_red.status_code == 307
    assert res_red.headers.get("location") == "https://example.com"

    print("\n--- TEST 3: Validation Abuse Checks (Expect Rejection) ---")
    abuse_payloads = [
        "javascript:alert(1)",
        "JaVaScRiPt:alert(1)",
        " javascript:alert(1) ",
        "data:text/html,<svg/onload=alert(1)>",
        "//evil.example.com"
    ]

    for payload in abuse_payloads:
        r = client.post("/links", json={"long_url": payload})
        print(f"Payload: '{payload}' -> Status: {r.status_code} (Rejected)")
        assert r.status_code in [400, 422]

    print("\n--- TEST 4: GET /health ---")
    res_h = client.get("/health")
    print("STATUS:", res_h.status_code)
    print("BODY:", res_h.json())
    assert res_h.status_code == 200

    print("\nMODULE_03_VERIFICATION_SUCCESS")

if __name__ == "__main__":
    main()
