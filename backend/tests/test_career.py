from datetime import date

import pytest
from test_api import client, fresh_db, signup  # noqa: F401

from app import ai, career
from app.learning import CATALOGUE, FIRST, IMPLIES, RESOURCES
from app.skills import ROLES, SKILLS

RESUME = """Asha Rao
asha.rao@example.com | +91 98765 43210 | linkedin.com/in/asha-rao
Summary
Software engineer with 3 years of experience.
Technical Skills
Python, SQL, Docker, LangChain, Excel
Experience
Built a Python service that cut report time by 40% for 200 users
Developed REST APIs with FastAPI for the billing team
Automated monthly reports and reduced manual work by 12 hours
Led the move of two apps to AWS with no downtime
Education
B.Tech, Computer Science
""" + "Worked closely with colleagues across the business to understand what they needed. " * 14


def ready(email="a@example.com", role="AI Engineer", **kw):
    h = signup(email)
    assert client.put("/api/resume/text", headers=h, json={"text": RESUME}).status_code == 200
    r = client.post("/api/career", headers=h, json={"role": role, "level": "mid", "hours": 10, "weeks": 12, **kw})
    assert r.status_code == 200, r.text
    return h, r.json()


def tick(h, task, done=True):
    r = client.put(f"/api/career/tasks/{task}", params={"done": done}, headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def test_catalogue_is_complete():
    assert set(CATALOGUE) == set(SKILLS)
    for name, c in CATALOGUE.items():
        assert len(c["topics"]) == 4 and len(c["resources"]) == 2 and c["project"]["build"] and c["hours"] >= 6, name
    assert all(r["url"].startswith("https://") for r in RESOURCES.values())
    assert {x for m in (FIRST, IMPLIES) for k, v in m.items() for x in (k, *v)} <= set(SKILLS)


def test_evidence_levels():
    s = career.read_skills(RESUME, ["Tableau"])
    assert s["Python"]["level"] == "shown" and s["AWS"]["level"] == "shown" and s["FastAPI"]["level"] == "shown"
    assert s["Docker"]["level"] == "listed" and s["Tableau"]["level"] == "listed"
    assert s["LLMs"]["level"] == "related" and "RAG" not in s


def test_score_adds_up_and_moves_the_right_way():
    t = career.role_target("AI Engineer")
    a = career.analyse(RESUME, t, "mid")
    assert a["score"] == sum(p["points"] for p in a["parts"]) and sum(p["max"] for p in a["parts"]) == 100
    assert all(c["ok"] for c in a["checks"]), a["checks"]
    assert career.analyse(RESUME, t, "mid", learned={"RAG"})["score"] > a["score"]
    assert career.analyse(RESUME, t, "senior")["score"] < a["score"]
    assert career.analyse("nothing useful here", t, "senior")["score"] < 10


@pytest.mark.parametrize("role", [r["title"] for r in ROLES])
@pytest.mark.parametrize("hours,weeks", [(3, 4), (10, 8), (40, 16)])
def test_plan_fits_the_time(role, hours, weeks):
    for text in ("x", RESUME):
        t = career.role_target(role)
        a = career.analyse(text, t, "entry")
        p = career.build_plan(t, a, hours, weeks, date(2027, 1, 4))
        ids = [x["id"] for w in p["weeks"] for x in w["tasks"]]
        assert len(ids) == len(set(ids))
        assert all(0 < w["hours"] <= hours for w in p["weeks"])
        assert all("/" not in i for i in ids)
        assert p["weeks"][0]["starts"] == "2027-01-04" and ids[-1].startswith("finish:")
        if len(p["skills"]) > 1:
            assert len(p["weeks"]) <= weeks + 1
        assert p["over"] == (len(p["weeks"]) > weeks)


def test_groundwork_comes_first():
    t = career.role_target("AI Engineer")
    p = career.build_plan(t, career.analyse("x", t, "entry"), 20, 16, date.today())
    s = p["skills"]
    assert s.index("Python") < s.index("Generative AI") < s.index("LLMs") < s.index("RAG")


def test_job_description_sets_the_target():
    jd = "We need Kubernetes, Terraform and Go. AWS and Kafka help."
    t = career.role_target("Platform Wizard", jd)
    assert t["core"][0] == "Kubernetes" and t["from_job"]
    assert career.role_target("Platform Wizard") is None
    h, d = ready(role="Platform Wizard", job_description=jd)
    assert d["plan"]["role"] == "Platform Wizard"


def test_api_flow():
    h = signup()
    assert client.get("/api/career", headers=h).json()["plan"] is None
    assert client.post("/api/career", headers=h, json={"role": "AI Engineer"}).status_code == 422
    h, d = ready("b@example.com")
    assert client.post("/api/career", headers=h, json={"role": "Astronaut"}).status_code == 422
    before = d["analysis"]["score"]
    rag = [t["id"] for w in d["plan"]["weeks"] for t in w["tasks"] if t["skill"] == "RAG" and t["kind"] == "project"]
    for t in rag:
        d = tick(h, t)
    assert d["analysis"]["score"] > before and d["plan"]["start_score"] == before
    # Rebuilding keeps the credit, and does not ask for RAG again.
    d = client.post("/api/career", headers=h, json={"role": "AI Engineer", "level": "mid", "hours": 5, "weeks": 8}).json()
    assert d["analysis"]["score"] > before and "RAG" not in d["plan"]["skills"] and d["plan"]["start_score"] == before
    assert client.put("/api/career/tasks/nope", params={"done": True}, headers=h).status_code == 404
    assert client.get("/api/career").status_code in (401, 403)


def test_finishing_every_week():
    h, d = ready()
    for w in d["plan"]["weeks"]:
        for t in w["tasks"]:
            d = tick(h, t["id"])
    assert d["plan"]["weeks_done"] == len(d["plan"]["weeks"])
    assert tick(h, d["plan"]["weeks"][0]["tasks"][0]["id"], False)["plan"]["weeks_done"] == len(d["plan"]["weeks"]) - 1


def test_community_is_opt_in_and_private():
    h1, d1 = ready("one@example.com")
    h2, _ = ready("two@example.com", role="Data Analyst")
    assert client.get("/api/community", headers=h1).json()["people"] == []
    for bad in ("one", "ab", "9876543210", "a@b.com", "<b>hi</b>"):
        assert client.put("/api/community", headers=h1, json={"nickname": bad}).status_code == 422, bad
    assert client.put("/api/community", headers=h1, json={"nickname": "NightOwl"}).status_code == 200
    assert client.put("/api/community", headers=h2, json={"nickname": "nightowl"}).status_code == 409
    assert client.put("/api/community", headers=h2, json={"nickname": "ChaiCoder"}).status_code == 200
    r = client.get("/api/community", headers=h2)
    assert "example.com" not in r.text and "Asha" not in r.text and "user_id" not in r.text
    d = r.json()
    assert d["count"] == 2 and d["average"] is None and [p["me"] for p in d["people"]].count(True) == 1
    assert client.get("/api/community", params={"role": "Data Analyst"}, headers=h1).json()["count"] == 1
    assert client.delete("/api/community", headers=h1).status_code == 204
    assert client.get("/api/community", headers=h2).json()["count"] == 1
    assert client.delete("/api/me", headers=h2).status_code == 204
    assert client.get("/api/community", headers=h1).json()["count"] == 0
    h3 = signup("three@example.com")
    assert client.put("/api/community", headers=h3, json={"nickname": "NewHere"}).status_code == 409


def test_ai_review(monkeypatch):
    h, _ = ready()
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert client.post("/api/career/review", headers=h).status_code == 503
    seen = {}
    monkeypatch.setattr(ai, "run_task", lambda task, resume, goal: seen.update(task=task, goal=goal) or "Good")
    assert client.post("/api/career/review", headers=h).json()["result"] == "Good"
    assert seen["task"] in ai.TASKS and "RAG" in seen["goal"]
