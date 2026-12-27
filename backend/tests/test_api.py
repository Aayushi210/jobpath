import os
os.environ["DATABASE_URL"] = "sqlite:///./test_jobpath.db"
import pytest
from fastapi.testclient import TestClient
from app.main import _attempts, app
from app.db import Base, engine
from app import ai

client = TestClient(app)


@pytest.fixture(autouse=True)
def fresh_db():
    _attempts.clear()
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield


def signup(email="a@example.com"):
    r = client.post("/api/auth/signup", json={"email": email, "password": "password123", "name": "A"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


def test_auth_flow():
    h = signup()
    assert client.get("/api/me", headers=h).json()["email"] == "a@example.com"
    assert client.post("/api/auth/signup", json={"email": "a@example.com", "password": "password123"}).status_code == 409
    assert client.post("/api/auth/login", json={"email": "a@example.com", "password": "wrong-pass"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "A@example.com", "password": "password123"}).status_code == 200
    assert client.get("/api/me").status_code == 401


def test_roadmap_progress():
    h = signup()
    r = client.get("/api/roadmap", headers=h).json()
    assert r["done"] == 0 and r["total"] > 20
    assert client.put("/api/roadmap/steps/f-roles?done=true", headers=h).status_code == 200
    assert client.put("/api/roadmap/steps/nope?done=true", headers=h).status_code == 404
    assert client.get("/api/roadmap", headers=h).json()["done"] == 1
    client.put("/api/roadmap/steps/f-roles?done=false", headers=h)
    assert client.get("/api/roadmap", headers=h).json()["done"] == 0


def test_applications_isolated_per_user():
    h1, h2 = signup("a@example.com"), signup("b@example.com")
    r = client.post("/api/applications", headers=h1, json={"company": "Acme", "role": "AI Engineer"})
    assert r.status_code == 201
    aid = r.json()["id"]
    for call in (client.get, client.delete):
        assert call(f"/api/applications/{aid}", headers=h2).status_code == 404
    assert client.patch(f"/api/applications/{aid}", headers=h2, json={"status": "applied"}).status_code == 404
    assert client.post("/api/applications", headers=h1, json={"company": "A", "role": "B", "status": "bogus"}).status_code == 422
    assert client.post("/api/applications", headers=h1, json={"company": "A", "role": "B", "url": "javascript:alert(1)"}).status_code == 422
    assert client.delete(f"/api/applications/{aid}", headers=h1).status_code == 204


def test_job_links():
    h = signup()
    r = client.get("/api/jobs/links", params={"role": "AI Engineer", "location": "Pune", "experience_years": 3}, headers=h)
    sites = {x["site"]: x["url"] for x in r.json()["links"]}
    assert "ai-engineer-jobs-in-pune" in sites["Naukri"]
    assert "keywords=AI+Engineer" in sites["LinkedIn"]
    r = client.get("/api/jobs/links", params={"role": "Python Developer", "remote": True}, headers=h)
    assert any("Remote" in x["site"] or "remoteok" in x["url"] for x in r.json()["links"])


def test_ai_validation_and_unavailable(monkeypatch):
    h = signup()
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert client.post("/api/ai", headers=h, json={"task": "cover_letter"}).status_code == 422
    body = {"task": "cover_letter", "resume": "Python dev", "job_description": "Need Python"}
    assert client.post("/api/ai", headers=h, json=body).status_code == 503
    monkeypatch.setattr(ai, "run_task", lambda *a, **k: "ok text")
    r = client.post("/api/ai", headers=h, json=body)
    assert r.status_code == 200 and r.json()["result"] == "ok text"
