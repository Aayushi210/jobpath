import io
from datetime import datetime, timedelta, timezone
import sqlite3
import subprocess
import sys

import httpx
from test_api import client, fresh_db, signup  # noqa: F401

from app import ai, autopilot, feeds
from app.db import SessionLocal
from app.matching import evaluate, location_ok, min_years_asked, title_fit
from app.resume import details
from app.skills import find_skills, suggest_roles

RULES = {"country": "India", "modes": ["remote", "onsite"], "cities": ["Pune", "Bengaluru"], "anywhere": False, "min_salary": 1500000, "max_years": 4, "min_score": 50, "per_day": 15, "exclude": ["Badcorp"]}
ANSWERS = {"name": "Asha Rao", "phone": "9876543210", "city": "Pune", "experience": "3.5", "current_title": "Software Engineer", "education": "B.Tech", "notice": "30 days", "expected_pay": "16 LPA", "relocate": "Yes", "authorised": "Yes"}
RESUME = "Asha Rao, asha@example.com, +91 98765 43210, linkedin.com/in/asha-rao github.com/asharao. 3.5 years of experience building Python, LangChain and RAG systems on AWS with FastAPI."
JD = "We need Python, LLMs, RAG and AWS. 2-4 years of experience. Kubernetes is a plus."


def jobicy(**kw):
    return {"id": 1, "url": "https://jobicy.com/jobs/1", "jobTitle": "AI Engineer", "companyName": "Acme &amp; Co", "jobGeo": "Anywhere", "pubDate": datetime.now(timezone.utc).isoformat(), "jobDescription": f"<p>{JD}</p><script>x()</script>", **kw}


def fake_feeds(monkeypatch, jobs):
    def get(url, params=None):
        if "jobicy" in url:
            return {"jobs": jobs}
        raise httpx.ConnectError("down")
    monkeypatch.setattr(feeds, "get_json", get)


def ready(h):
    client.put("/api/hunt", headers=h, json={"skills": [{"name": s, "years": 3} for s in ["python", "LLMs", "RAG", "AWS", "LangChain"]], "roles": ["AI Engineer"], "answers": ANSWERS, "rules": RULES})
    assert client.put("/api/resume/text", headers=h, json={"text": RESUME}).status_code == 200
    r = client.put("/api/hunt", headers=h, json={"setup_done": True})
    assert r.status_code == 200, r.text
    return r.json()


def test_skill_detection_avoids_common_words():
    assert find_skills("You will excel and react quickly; go to market with a swift rest") == ["React"] or find_skills("You will excel, go to market with a swift rest") == []
    assert set(find_skills("C#, C++ and ASP.NET. Also Node.js, Excel.")) == {"C#", "C++", ".NET", "Node.js", "Excel"}
    assert "Java" not in find_skills("JavaScript")


def test_role_suggestions():
    top = suggest_roles(["python", "LLM", "RAG", "LangChain", "AWS"])
    assert top[0]["title"] == "AI Engineer" and top[0]["learn"]
    assert suggest_roles(["Tally", "Excel", "Accounting"])[0]["title"] == "Accountant"
    assert suggest_roles([]) == []


def test_title_and_experience():
    assert title_fit("Senior Generative AI Engineer (Remote)", ["AI Engineer"]) == 1
    assert title_fit("Sales Manager", ["AI Engineer"]) == 0
    assert title_fit("Civil Engineer", ["AI Engineer"]) < 0.5
    assert min_years_asked("3-5 years of experience") == 3
    assert min_years_asked("Minimum 6+ years experience, 2 years experience in Go") == 6
    assert min_years_asked("20 years in business") is None


def test_locations():
    ok = lambda loc, remote=False, **r: location_ok({"location": loc, "remote": remote}, {**RULES, **r})[0]
    assert ok("Bangalore, Karnataka") and ok("Pune") and not ok("Berlin") and not ok("Chennai, India")
    assert ok("Chennai, India", anywhere=True)
    assert ok("Anywhere", True) and ok("APAC", True) and ok("", True) and not ok("USA", True) and not ok("Indiana", True)
    assert not ok("Pune", modes=["remote"])


def test_rules_block_with_reasons():
    job = {"title": "AI Engineer", "company": "X", "location": "Pune", "remote": False, "description": JD, "salary_max": 1800000, "currency": "INR"}
    sk = [{"name": s} for s in ["Python", "LLMs", "RAG", "AWS"]]
    ev = lambda **k: evaluate({**job, **k}, sk, ["AI Engineer"], RULES)
    good = ev()
    assert good["blocked"] is None and good["missing"] == ["Kubernetes"]
    assert "pays less" in ev(salary_max=900000)["blocked"]
    assert ev(salary_max=90000, currency="USD")["blocked"] is None
    assert "experience" in ev(description="8+ years of experience with Python")["blocked"]
    assert "exclude" in ev(company="Badcorp India")["blocked"]


def test_setup_must_be_complete():
    h = signup()
    assert client.get("/api/hunt", headers=h).json()["need"] == ["skills", "roles", "resume", "answers"]
    assert client.put("/api/hunt", headers=h, json={"setup_done": True}).status_code == 422
    assert client.post("/api/hunt/run", headers=h).status_code == 409
    assert ready(h)["need"] == []


def test_resume_files():
    h = signup()
    from docx import Document
    d, buf = Document(), io.BytesIO()
    d.add_paragraph(RESUME)
    d.save(buf)
    r = client.post("/api/resume", headers=h, files={"file": ("../../cv.docx", buf.getvalue())})
    assert r.status_code == 200 and r.json()["filename"] == "cv.docx" and "LangChain" in r.json()["found"]["skills"]
    assert r.json()["found"]["answers"]["experience"] == "3.5"
    assert client.get("/api/resume/file", headers=h).content == buf.getvalue()
    for name, data in (("a.pdf", b"not a pdf"), ("a.exe", b"x" * 200), ("a.txt", b"short"), ("a.txt", b"x" * (5 * 1024 * 1024 + 1))):
        assert client.post("/api/resume", headers=h, files={"file": (name, data)}).status_code == 422
    assert details(RESUME)["answers"]["linkedin"] == "linkedin.com/in/asha-rao"
    assert "Git" not in details(RESUME)["skills"]
    assert client.get("/api/resume", headers=signup("b@example.com")).json()["text"] == ""


def test_autopilot_end_to_end(monkeypatch):
    h = signup()
    ready(h)
    fake_feeds(monkeypatch, [jobicy(), jobicy(id=2, jobTitle="Sales Manager"), jobicy(id=3, companyName="US Co", jobGeo="USA"), jobicy(id=4, url="javascript:alert(1)")])
    r = client.post("/api/hunt/run", headers=h).json()
    assert r["checked"] == 3 and r["added"] == 1, r
    assert {s["name"]: s["status"] for s in r["sources"]} == {"Jobicy": "ok", "Arbeitnow": "failed", "Adzuna": "off"}
    card = client.get("/api/applications", headers=h).json()["applications"][0]
    assert card["status"] == "saved" and card["company"] == "Acme & Co" and card["ready"]
    kit = client.get(f"/api/applications/{card['id']}", headers=h).json()
    assert "x()" not in kit["description"] and "Acme & Co" in kit["cover_letter"] and "Asha Rao" in kit["cover_letter"]
    assert {"q": "Years of experience in Python", "a": "3"} in kit["answers"]
    # Submitting is the user's step, then the card is finished.
    assert client.patch(f"/api/applications/{card['id']}", headers=h, json={"status": "applying"}).json()["applied_at"] is None
    assert client.patch(f"/api/applications/{card['id']}", headers=h, json={"status": "applied"}).json()["applied_at"]
    assert client.post("/api/hunt/run", headers=h).json()["added"] == 0
    # A removed job stays removed.
    client.delete(f"/api/applications/{card['id']}", headers=h)
    assert client.post("/api/hunt/run", headers=h).json()["added"] == 0
    assert client.get("/api/applications", headers=h).json()["applications"] == []


def test_daily_cap_and_schedule(monkeypatch):
    h = signup()
    ready(h)
    client.put("/api/hunt", headers=h, json={"rules": {**RULES, "per_day": 2}, "autopilot": True})
    fake_feeds(monkeypatch, [jobicy(id=i, companyName=f"Co {i}") for i in range(5)])
    autopilot.tick(20)
    assert len(client.get("/api/applications", headers=h).json()["applications"]) == 2
    last = client.get("/api/hunt", headers=h).json()["last_run"]
    assert last["added"] == 2 and last["held"] == 3
    autopilot.tick(20)  # not due yet, and the cap is used up
    assert len(client.get("/api/applications", headers=h).json()["applications"]) == 2


def test_only_fresh_jobs(monkeypatch):
    h = signup()
    ready(h)
    ago = lambda **k: (datetime.now(timezone.utc) - timedelta(**k)).isoformat()
    fake_feeds(monkeypatch, [jobicy(id=1, companyName="New", pubDate=ago(hours=23)), jobicy(id=2, companyName="Old", pubDate=ago(hours=25)), jobicy(id=3, companyName="Undated", pubDate="")])
    r = client.post("/api/hunt/run", headers=h).json()
    assert r["added"] == 1 and dict(r["skipped"]) == {"posted more than 24 hours ago": 1, "with no posting date": 1}
    client.put("/api/hunt", headers=h, json={"rules": {**RULES, "max_age_hours": 72}})
    assert client.post("/api/hunt/run", headers=h).json()["added"] == 1
    cards = client.get("/api/applications", headers=h).json()["applications"]
    assert {c["company"] for c in cards} == {"New", "Old"} and all(c["posted_at"].endswith("Z") for c in cards)


def test_posting_times():
    assert feeds.when("2026-12-01T10:00:00+05:30") == datetime(2026, 12, 1, 4, 30)
    assert feeds.when("2026-12-01T10:00:00Z") == feeds.when("2026-12-01 10:00:00") == datetime(2026, 12, 1, 10)
    assert feeds.when(0) == datetime(1970, 1, 1) and feeds.when("soon") is None and feeds.when(None) is None


def test_ai_letters_keep_user_edits(monkeypatch):
    h = signup()
    ready(h)
    monkeypatch.setattr(ai, "available", lambda: False)
    fake_feeds(monkeypatch, [jobicy(), jobicy(id=2, companyName="Edited Co")])
    client.post("/api/hunt/run", headers=h)
    cards = {c["company"]: c["id"] for c in client.get("/api/applications", headers=h).json()["applications"]}
    client.patch(f"/api/applications/{cards['Edited Co']}", headers=h, json={"cover_letter": "Mine"})
    monkeypatch.setattr(ai, "available", lambda: True)
    monkeypatch.setattr(ai, "run_task", lambda *a, **k: "AI letter")
    uid = client.get("/api/me", headers=h).json()["id"]
    autopilot.write_letters(uid, 20)
    get = lambda c: client.get(f"/api/applications/{cards[c]}", headers=h).json()
    assert get("Acme & Co")["cover_letter"] == "AI letter" and get("Acme & Co")["letter_by"] == "ai"
    assert get("Edited Co")["cover_letter"] == "Mine"


def test_adzuna_parse():
    j = feeds.parse_adzuna({"results": [{"id": "9", "title": "<strong>Python</strong> Developer", "company": {"display_name": "Z"}, "location": {"display_name": "Pune, Maharashtra"}, "redirect_url": "https://www.adzuna.in/x", "description": "Work from home", "salary_min": 1200000, "salary_max": 1800000, "salary_is_predicted": "1"}]}, "India")[0]
    assert j["title"] == "Python Developer" and j["remote"] and j["salary_max"] is None and j["currency"] == "INR"


def test_delete_account():
    h = signup()
    ready(h)
    assert client.delete("/api/me", headers=h).status_code == 204
    assert client.get("/api/me", headers=h).status_code == 401
    from app.models import HuntProfile, Resume
    with SessionLocal() as db:
        assert db.query(HuntProfile).count() == 0 and db.query(Resume).count() == 0


def test_login_is_throttled():
    codes = [client.post("/api/auth/login", json={"email": "z@example.com", "password": "nope"}).status_code for _ in range(11)]
    assert codes[0] == 401 and codes[-1] == 429


def test_old_database_is_upgraded(tmp_path):
    db = tmp_path / "old.db"
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE applications (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, company VARCHAR(160) NOT NULL, role VARCHAR(160) NOT NULL, status VARCHAR(32) NOT NULL, url VARCHAR(500) NOT NULL, location VARCHAR(160) NOT NULL, notes TEXT NOT NULL, follow_up DATE, created_at DATETIME NOT NULL, updated_at DATETIME NOT NULL)")
    con.execute("INSERT INTO applications VALUES (1,1,'Old','Dev','applied','','','',NULL,'2026-12-01 00:00:00.000000','2026-12-01 00:00:00.000000')")
    con.commit()
    code = "from app.db import *;from app.models import Application;upgrade_schema();upgrade_schema();s=SessionLocal();a=s.get(Application,1);print(a.company,a.source,a.match)"
    out = subprocess.run([sys.executable, "-c", code], env={"DATABASE_URL": f"sqlite:///{db}", "PATH": ""}, capture_output=True, text=True)
    assert out.stdout.strip() == "Old You None", out.stderr
