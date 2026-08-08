import sys
import os
import concurrent.futures
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.main import app

def main():
    client = TestClient(app)
    
    # 1. Create a link
    res = client.post("/links", json={"long_url": "https://example.com"})
    assert res.status_code == 201
    code = res.json()["code"]

    print(f"Created short link '{code}' for concurrency testing.")

    # 2. Fire 20 concurrent requests to GET /r/{code}
    def fetch():
        r = client.get(f"/r/{code}", follow_redirects=False)
        return r.status_code

    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        futures = [executor.submit(fetch) for _ in range(20)]
        results = [f.result() for f in futures]

    redirects = [r for r in results if r == 307]
    errors = [r for r in results if r == 500]

    print(f"Results: {len(redirects)} redirects (HTTP 307), {len(errors)} errors (HTTP 500).")
    assert len(errors) == 0, f"Race condition failure detected: {len(errors)} HTTP 500 errors"
    print("CONCURRENCY REPRODUCTION TEST PASSED: ZERO 500 ERRORS!")

if __name__ == "__main__":
    main()
