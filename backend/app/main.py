import os
import time
from contextlib import asynccontextmanager
from datetime import date, datetime
from typing import Literal

from fastapi import BackgroundTasks, Depends, FastAPI, File, HTTPException, Query, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr, Field, field_validator
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from . import ai, autopilot, kit
from . import resume as resumes
from .career_api import router as career_router
from .db import get_db, upgrade_schema
from .jobs import clean_links
from .matching import COUNTRY, evaluate
from .models import AIUsage, Application, CareerPlan, CommunityMember, HuntProfile, Resume, StepProgress, User
from .roadmap import ROADMAP, STATUSES, all_step_ids
from .security import current_user, hash_password, make_token, verify_password
from .skills import SKILLS, canonical, suggest_roles

AI_DAILY_LIMIT = int(os.getenv("AI_DAILY_LIMIT", "20"))



@asynccontextmanager
async def lifespan(_):
    if os.getenv("AUTOPILOT", "on") == "on":
        autopilot.start(AI_DAILY_LIMIT)
    yield


app = FastAPI(title="JobPath API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)
upgrade_schema()


# ---------- schemas ----------
class Signup(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    name: str = Field(default="", max_length=120)


class Login(BaseModel):
    email: EmailStr
    password: str


class ProfileIn(BaseModel):
    name: str = Field(default="", max_length=120)
    target_role: str = Field(default="", max_length=160)
    target_locations: str = Field(default="", max_length=255)


Status = Literal["saved", "applying", "applied", "screening", "interview", "offer", "rejected", "withdrawn"]


def _web_url(v: str | None) -> str | None:
    if v and not v.lower().startswith(("https://", "http://")):
        raise ValueError("The job link must start with https:// or http://")
    return v


class ApplicationIn(BaseModel):
    company: str = Field(min_length=1, max_length=160)
    role: str = Field(min_length=1, max_length=160)
    status: Status = "saved"
    url: str = Field(default="", max_length=2000)
    location: str = Field(default="", max_length=160)
    notes: str = Field(default="", max_length=5000)
    description: str = Field(default="", max_length=20000)
    follow_up: date | None = None

    check_url = field_validator("url")(_web_url)


class ApplicationPatch(BaseModel):
    company: str = Field(default="", min_length=1, max_length=160)
    role: str = Field(default="", min_length=1, max_length=160)
    status: Status = "saved"
    url: str = Field(default="", max_length=2000)
    location: str = Field(default="", max_length=160)
    notes: str = Field(default="", max_length=5000)
    cover_letter: str = Field(default="", max_length=10000)
    follow_up: date | None = None

    check_url = field_validator("url")(_web_url)


class SkillIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    years: float | None = Field(default=None, ge=0, le=50)


class RulesIn(BaseModel):
    country: str = Field(default="India", max_length=60)
    modes: list[Literal["remote", "onsite"]] = ["remote", "onsite"]
    cities: list[str] = Field(default=[], max_length=20)
    anywhere: bool = False
    min_salary: float | None = Field(default=None, ge=0)
    max_years: float | None = Field(default=None, ge=0, le=50)
    min_score: int = Field(default=50, ge=0, le=100)
    max_age_hours: Literal[24, 72, 168] = 24
    per_day: int = Field(default=15, ge=1, le=50)
    exclude: list[str] = Field(default=[], max_length=50)

    @field_validator("country")
    @classmethod
    def known(cls, v):
        if v not in COUNTRY:
            raise ValueError("Choose a country from the list")
        return v


class HuntIn(BaseModel):
    skills: list[SkillIn] | None = Field(default=None, max_length=60)
    roles: list[str] | None = Field(default=None, max_length=8)
    answers: dict[str, str] | None = None
    rules: RulesIn | None = None
    autopilot: bool | None = None
    setup_done: bool | None = None


class SuggestIn(BaseModel):
    skills: list[str] = Field(max_length=60)


class ResumeText(BaseModel):
    text: str = Field(min_length=80, max_length=40000)


class AIIn(BaseModel):
    task: Literal["tailor_resume", "cover_letter", "interview_questions", "referral_message", "answer_review"]
    resume: str = Field(default="", max_length=20000)
    job_description: str = Field(default="", max_length=20000)
    extra: str = Field(default="", max_length=4000)


def user_out(u: User) -> dict:
    return {"id": u.id, "email": u.email, "name": u.name, "target_role": u.target_role, "target_locations": u.target_locations}


def app_out(a: Application, full: bool = False) -> dict:
    out = {
        "id": a.id, "company": a.company, "role": a.role, "status": a.status, "url": a.url, "location": a.location, "source": a.source,
        "match": a.match, "follow_up": a.follow_up.isoformat() if a.follow_up else None, "ready": bool(a.cover_letter),
        "posted_at": a.posted_at.isoformat() + "Z" if a.posted_at else None, "created_at": a.created_at.isoformat() + "Z", "applied_at": a.applied_at.isoformat() + "Z" if a.applied_at else None,
    }
    if full:
        out |= {"notes": a.notes, "description": a.description, "cover_letter": a.cover_letter, "letter_by": a.letter_by}
    return out


def hunt(db: Session, user: User) -> HuntProfile:
    p = db.scalar(select(HuntProfile).where(HuntProfile.user_id == user.id))
    if not p:
        p = HuntProfile(user_id=user.id, skills=[], roles=[user.target_role] if user.target_role else [], answers={}, rules=RulesIn().model_dump())
        db.add(p)
        db.commit()
    return p


_attempts: dict[str, list[float]] = {}


def throttle(key: str, limit: int, seconds: int):
    """Small in-memory limit. With several servers, put a shared limiter (e.g. at the load balancer) in front as well."""
    now = time.time()
    if len(_attempts) > 20000:
        _attempts.clear()
    recent = [t for t in _attempts.get(key, []) if now - t < seconds]
    if len(recent) >= limit:
        raise HTTPException(429, "Too many tries. Wait a few minutes and try again.")
    _attempts[key] = recent + [now]


# ---------- auth ----------
@app.post("/api/auth/signup")
def signup(body: Signup, request: Request, db: Session = Depends(get_db)):
    throttle(f"signup:{request.client.host}", 20, 3600)
    email = body.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "An account with this email already exists")
    user = User(email=email, name=body.name.strip(), password_hash=hash_password(body.password))
    db.add(user)
    db.commit()
    return {"token": make_token(user.id), "user": user_out(user)}


@app.post("/api/auth/login")
def login(body: Login, db: Session = Depends(get_db)):
    throttle(f"login:{body.email.lower()}", 10, 900)
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    return {"token": make_token(user.id), "user": user_out(user)}


@app.get("/api/me")
def me(user: User = Depends(current_user)):
    return user_out(user)


@app.put("/api/me")
def update_me(body: ProfileIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    user.name = body.name.strip()
    user.target_role = body.target_role.strip()
    user.target_locations = body.target_locations.strip()
    db.add(user)
    db.commit()
    return user_out(user)


# ---------- roadmap ----------
@app.get("/api/roadmap")
def roadmap(user: User = Depends(current_user), db: Session = Depends(get_db)):
    done = set(db.scalars(select(StepProgress.step_id).where(StepProgress.user_id == user.id)))
    phases = []
    total = 0
    for p in ROADMAP:
        steps = [{**s, "done": s["id"] in done} for s in p["steps"]]
        total += len(steps)
        phases.append({**p, "steps": steps, "done_count": sum(s["done"] for s in steps)})
    return {"phases": phases, "total": total, "done": len(done & all_step_ids())}


@app.put("/api/roadmap/steps/{step_id}")
def set_step(step_id: str, done: bool = Query(...), user: User = Depends(current_user), db: Session = Depends(get_db)):
    if step_id not in all_step_ids():
        raise HTTPException(404, "Unknown step")
    row = db.scalar(select(StepProgress).where(StepProgress.user_id == user.id, StepProgress.step_id == step_id))
    if done and not row:
        db.add(StepProgress(user_id=user.id, step_id=step_id))
    elif not done and row:
        db.delete(row)
    db.commit()
    return {"step_id": step_id, "done": done}


# ---------- job finder ----------
@app.get("/api/jobs/links")
def job_links(
    role: str = Query(min_length=2, max_length=160),
    location: str = Query(default="", max_length=160),
    remote: bool = False,
    experience_years: int | None = Query(default=None, ge=0, le=40),
    user: User = Depends(current_user),
):
    return {"links": clean_links(role, location, remote, experience_years)}


# ---------- step 1: skills and role suggestions (open to visitors) ----------
@app.get("/api/catalog")
def catalog():
    return {"skills": sorted(SKILLS), "questions": [{"key": k, "label": label, "required": req} for k, label, _, req in kit.QUESTIONS],
            "countries": {c: v[0] for c, v in COUNTRY.items()}}


@app.post("/api/suggest")
def suggest(body: SuggestIn):
    return {"roles": suggest_roles([s[:60] for s in body.skills])}


# ---------- hunt profile ----------
def hunt_out(db: Session, user: User, p: HuntProfile) -> dict:
    r = db.execute(select(Resume.filename, Resume.updated_at, func.length(Resume.text), Resume.data.is_not(None)).where(Resume.user_id == user.id)).first()
    need = []
    if not p.skills:
        need.append("skills")
    if not p.roles:
        need.append("roles")
    if not r:
        need.append("resume")
    if any(req and not (p.answers or {}).get(k) for k, _, _, req in kit.QUESTIONS) or not user.name:
        need.append("answers")
    return {
        "name": user.name, "skills": p.skills, "roles": p.roles, "answers": p.answers, "rules": p.rules, "autopilot": p.autopilot, "setup_done": p.setup_done,
        "need": need, "last_run": p.last_run, "last_run_at": p.last_run_at.isoformat() + "Z" if p.last_run_at else None, "ai": ai.available(),
        "resume": {"filename": r[0], "updated_at": r[1].isoformat() + "Z", "chars": r[2], "has_file": r[3]} if r else None,
    }


@app.get("/api/hunt")
def get_hunt(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return hunt_out(db, user, hunt(db, user))


@app.put("/api/hunt")
def put_hunt(body: HuntIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = hunt(db, user)
    if body.skills is not None:
        seen = {}
        for s in body.skills:
            seen.setdefault(canonical(s.name), s.years)
        p.skills = [{"name": n, "years": y} for n, y in seen.items() if n]
    if body.roles is not None:
        p.roles = list(dict.fromkeys(" ".join(r.split())[:80] for r in body.roles if r.strip()))
        user.target_role = p.roles[0] if p.roles else ""
    if body.answers is not None:
        known = {q[0] for q in kit.QUESTIONS}
        p.answers = {k: v.strip()[:1500] for k, v in body.answers.items() if k in known and v.strip()}
        if "name" in body.answers:
            user.name = body.answers["name"].strip()[:120]
    if body.rules is not None:
        p.rules = body.rules.model_dump()
        p.rules["cities"] = [c.strip()[:60] for c in p.rules["cities"] if c.strip()]
        p.rules["exclude"] = [c.strip()[:60] for c in p.rules["exclude"] if c.strip()]
        user.target_locations = ", ".join(p.rules["cities"])[:255]
    if body.autopilot is not None:
        p.autopilot = body.autopilot
    if body.setup_done:
        need = hunt_out(db, user, p)["need"]
        if need:
            raise HTTPException(422, "Finish these steps first: " + ", ".join(need))
        p.setup_done = True
    db.add(user)
    db.commit()
    return hunt_out(db, user, p)


@app.post("/api/hunt/run")
def run_hunt(tasks: BackgroundTasks, user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = hunt(db, user)
    if not p.setup_done:
        raise HTTPException(409, "Finish setup first, so JobPath knows what to look for.")
    throttle(f"run:{user.id}", 10, 600)
    result = autopilot.run(db, user, p)
    tasks.add_task(autopilot.write_letters, user.id, AI_DAILY_LIMIT)
    return result


# ---------- resume ----------
def _save_resume(db: Session, user: User, filename: str, data: bytes | None, text: str) -> dict:
    r = db.scalar(select(Resume).where(Resume.user_id == user.id)) or Resume(user_id=user.id)
    r.filename, r.data, r.text, r.updated_at = filename[-200:], data, text, datetime.utcnow()
    db.add(r)
    db.commit()
    return {"filename": r.filename, "found": resumes.details(text)}


@app.post("/api/resume")
def upload_resume(file: UploadFile = File(...), user: User = Depends(current_user), db: Session = Depends(get_db)):
    data = file.file.read(resumes.MAX_BYTES + 1)
    name = os.path.basename((file.filename or "resume").replace("\\", "/"))
    try:
        text = resumes.extract_text(name, data)
    except resumes.ResumeError as e:
        raise HTTPException(422, str(e))
    return _save_resume(db, user, name, data, text)


@app.put("/api/resume/text")
def paste_resume(body: ResumeText, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return _save_resume(db, user, "Pasted resume", None, body.text)


@app.get("/api/resume")
def get_resume(user: User = Depends(current_user), db: Session = Depends(get_db)):
    text = db.scalar(select(Resume.text).where(Resume.user_id == user.id))
    return {"text": text or ""}


@app.get("/api/resume/file")
def resume_file(user: User = Depends(current_user), db: Session = Depends(get_db)):
    r = db.scalar(select(Resume).where(Resume.user_id == user.id))
    if not r:
        raise HTTPException(404, "No resume saved yet")
    return Response(r.data or r.text.encode(), media_type="application/octet-stream", headers={"X-Content-Type-Options": "nosniff"})


@app.delete("/api/me", status_code=204)
def delete_me(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Removes the account with everything stored about the person."""
    for m in (Application, StepProgress, AIUsage, HuntProfile, Resume, CareerPlan, CommunityMember):
        db.execute(delete(m).where(m.user_id == user.id))
    db.delete(user)
    db.commit()


# ---------- board ----------
@app.get("/api/applications")
def list_apps(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(Application).where(Application.user_id == user.id, Application.status != "skipped").order_by(Application.updated_at.desc())).all()
    return {"applications": [app_out(a) for a in rows], "statuses": STATUSES}


@app.post("/api/applications", status_code=201)
def create_app(body: ApplicationIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = hunt(db, user)
    a = Application(user_id=user.id, source="You", **body.model_dump())
    if body.description:
        job = {"title": body.role, "company": body.company, "location": body.location, "remote": "remote" in body.location.lower(), "description": body.description}
        # The user chose this job, so the rules are not applied to it. Only the skills comparison is kept.
        m = evaluate(job, p.skills or [], p.roles or [], p.rules or {})
        a.match = {**m, "blocked": None, "notes": []}
    if a.status in ("saved", "applying"):
        a.cover_letter, a.letter_by = kit.basic_letter(user, p, a), "basic"
    else:
        a.applied_at = datetime.utcnow()
    db.add(a)
    db.commit()
    return app_out(a, full=True)


def _own(db: Session, user: User, app_id: int) -> Application:
    a = db.get(Application, app_id)
    if not a or a.user_id != user.id or a.status == "skipped":
        raise HTTPException(404, "Application not found")
    return a


@app.get("/api/applications/{app_id}")
def get_app(app_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    a = _own(db, user, app_id)
    return {**app_out(a, full=True), "answers": kit.answers_for(user, hunt(db, user), a)}


@app.patch("/api/applications/{app_id}")
def update_app(app_id: int, body: ApplicationPatch, user: User = Depends(current_user), db: Session = Depends(get_db)):
    a = _own(db, user, app_id)
    data = body.model_dump(exclude_unset=True)
    if "cover_letter" in data and data["cover_letter"] != a.cover_letter:
        a.letter_by = "you"
    if data.get("status") in ("saved", "applying"):
        a.applied_at = None
    elif "status" in data and not a.applied_at:
        a.applied_at = datetime.utcnow()
    for k, v in data.items():
        setattr(a, k, v)
    db.commit()
    return app_out(a, full=True)


@app.post("/api/applications/{app_id}/letter")
def ai_letter(app_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    a = _own(db, user, app_id)
    if not a.description.strip():
        raise HTTPException(422, "This card has no job description. Add one so the letter can be written for the job.")
    text = db.scalar(select(Resume.text).where(Resume.user_id == user.id))
    r = ai_run(AIIn(task="cover_letter", resume=(text or "")[:20000], job_description=f"{a.role} at {a.company}\n{a.description}"[:20000]), user, db)
    a.cover_letter, a.letter_by = r["result"], "ai"
    db.commit()
    return app_out(a, full=True)


@app.delete("/api/applications/{app_id}", status_code=204)
def delete_app(app_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    a = _own(db, user, app_id)
    if a.job_key:
        # Remember found jobs that were removed, so autopilot does not bring them back.
        a.status, a.description, a.cover_letter, a.notes, a.match = "skipped", "", "", "", None
    else:
        db.delete(a)
    db.commit()


# ---------- AI helpers ----------
@app.post("/api/ai")
def ai_run(body: AIIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    left = autopilot.ai_left(db, user.id, AI_DAILY_LIMIT)
    if not left:
        raise HTTPException(429, f"Daily AI limit reached ({AI_DAILY_LIMIT}). Try again tomorrow.")
    if body.task != "answer_review" and not body.resume.strip():
        raise HTTPException(422, "Please paste your resume text.")
    if body.task in ("tailor_resume", "cover_letter", "interview_questions", "referral_message") and not body.job_description.strip():
        raise HTTPException(422, "Please paste the job description.")
    if body.task == "answer_review" and not body.extra.strip():
        raise HTTPException(422, "Please provide the question and your draft answer.")
    try:
        text = ai.run_task(body.task, body.resume, body.job_description, body.extra)
    except ai.AIUnavailable as e:
        raise HTTPException(503, str(e))
    except Exception:
        raise HTTPException(502, "The AI service had a problem. Please try again.")
    db.add(AIUsage(user_id=user.id, task=body.task))
    db.commit()
    return {"result": text, "remaining_today": left - 1}


@app.get("/api/health")
def health():
    return {"ok": True}


app.include_router(career_router)


# ---------- serve built frontend (production) ----------
DIST = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist")
if os.path.isdir(DIST):
    app.mount("/assets", StaticFiles(directory=os.path.join(DIST, "assets")), name="assets")

    @app.get("/{path:path}")
    def spa(path: str):
        if path.startswith("api/"):
            raise HTTPException(404, "Not found")
        root = os.path.realpath(DIST)
        full = os.path.realpath(os.path.join(root, path))
        if path and full.startswith(root + os.sep) and os.path.isfile(full):
            return FileResponse(full)
        return FileResponse(os.path.join(DIST, "index.html"))
