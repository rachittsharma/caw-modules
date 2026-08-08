import os
import pytest
from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True

def test_create_short_link():
    payload = {
        "long_url": "https://example.com/deep-link-test"
    }
    response = client.post("/links", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "code" in data
    assert data["long_url"] == "https://example.com/deep-link-test"
    assert "/r/" in data["short_url"]

def test_create_link_with_custom_code():
    custom_code = "my-awesome-link"
    payload = {
        "long_url": "https://github.com",
        "custom_code": custom_code
    }
    response = client.post("/links", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["code"] == custom_code

def test_custom_code_duplicate_conflict():
    custom_code = "dup-code-test"
    payload = {
        "long_url": "https://python.org",
        "custom_code": custom_code
    }
    resp1 = client.post("/links", json=payload)
    assert resp1.status_code == 201

    resp2 = client.post("/links", json=payload)
    assert resp2.status_code == 409
    assert "already taken" in resp2.json()["detail"]

def test_redirect_and_click_recording():
    payload = {
        "long_url": "https://fastapi.tiangolo.com"
    }
    create_resp = client.post("/links", json=payload)
    link_data = create_resp.json()
    code = link_data["code"]
    link_id = link_data["id"]

    # Perform redirect request with User-Agent header
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0"}
    redirect_resp = client.get(f"/r/{code}", headers=headers, follow_redirects=False)
    assert redirect_resp.status_code == 307
    assert redirect_resp.headers["location"] == "https://fastapi.tiangolo.com"

    # Fetch analytics
    analytics_resp = client.get(f"/links/{link_id}/analytics")
    assert analytics_resp.status_code == 200
    analytics_data = analytics_resp.json()
    assert analytics_data["total_clicks"] >= 1
    assert len(analytics_data["top_browsers"]) > 0

def test_link_qr_endpoint():
    payload = {
        "long_url": "https://news.ycombinator.com"
    }
    create_resp = client.post("/links", json=payload)
    link_id = create_resp.json()["id"]

    qr_resp = client.get(f"/links/{link_id}/qr")
    assert qr_resp.status_code == 200
    assert qr_resp.headers["content-type"] == "image/svg+xml"
    assert "<svg" in qr_resp.text

def test_delete_link():
    payload = {
        "long_url": "https://to-be-deleted.com"
    }
    create_resp = client.post("/links", json=payload)
    link_id = create_resp.json()["id"]

    del_resp = client.delete(f"/links/{link_id}")
    assert del_resp.status_code == 204

    get_resp = client.get(f"/links/{link_id}")
    assert get_resp.status_code == 404
