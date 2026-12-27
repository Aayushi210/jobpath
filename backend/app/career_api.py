"""Routes for the career navigator and the opt-in community board."""
import os
import re
from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import ai, autopilot, career
from .db import get_db
from .models import AIUsage, CareerPlan, CommunityMember, HuntProfile, Resume, User
from .security import current_user
from .skills import ROLES

router = APIRouter(prefix="/api")
SMALL_GROUP = 5  # averages for fewer people than this could give someone's score away


class PlanIn(BaseModel):
    role: str = Field(min_length=2, max_length=80)
    level: Literal["entry", "mid", "senior"] = "entry"
    hours: int = Field(default=8, ge=3, le=40)
    weeks: Literal[4, 8, 12, 16] = 8
    job_description: str = Field(default="", max_length=20000)


class JoinIn(BaseModel):
    nickname: str = Field(max_length=40)

    @field_validator("nickname")
    @classmethod
    def valid(cls, v):
        v = v.strip()
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{2,19}", v):
            raise ValueError("Use 3 to 20 letters, numbers, - or _ for the nickname")
        if re.fullmatch(r"[\d_-]+", v):
            raise ValueError("Use at least one letter in the nickname, and never a phone number")
        return v


def _plan(db: Session, user: User) -> CareerPlan | None:
    return db.scalar(select(CareerPlan).where(CareerPlan.user_id == user.id))


def _facts(db: Session, user: User) -> tuple[str, list[str], str]:
    text = db.scalar(select(Resume.text).where(Resume.user_id == user.id)) or ""
    p = db.scalar(select(HuntProfile).where(HuntProfile.user_id == user.id))
    return text, [s["name"] for s in (p.skills if p else None) or []], ((p.answers if p else None) or {}).get("experience", "")


def _learned(cp: CareerPlan) -> set[str]:
    return set(cp.learned or []) | career.finished_skills(cp.plan, set(cp.done or []))


def _refresh(db: Session, user: User, cp: CareerPlan) -> dict:
    """Scores the current resume again, so a new upload or a finished project shows up straight away."""
    text, skills, exp = _facts(db, user)
    a = career.analyse(text, cp.target, cp.level, skills, exp, _learned(cp))
    if cp.score != a["score"]:
        cp.score = a["score"]
        db.commit()
    return a


def _out(db: Session, user: User) -> dict:
    cp = _plan(db, user)
    r = db.execute(select(Resume.filename, Resume.updated_at).where(Resume.user_id == user.id)).first()
    out = {"roles": [x["title"] for x in ROLES], "levels": [{"id": k, "label": v[0]} for k, v in career.LEVELS.items()], "resume": r[0] if r else None, "ai": ai.available(), "analysis": None, "plan": None}
    if cp and r:
        a = _refresh(db, user, cp)
        done = set(cp.done or [])
        weeks = [{**w, "tasks": [{**t, "done": t["id"] in done} for t in w["tasks"]]} for w in cp.plan["weeks"]]
        member = db.scalar(select(CommunityMember.nickname).where(CommunityMember.user_id == user.id))
        out |= {"analysis": a, "plan": {**cp.plan, "weeks": weeks, "role": cp.target["role"], "from_job": cp.target["from_job"], "level": cp.level, "hours": cp.hours, "length": cp.weeks,
                "start_score": cp.start_score, "weeks_done": career.weeks_done(cp.plan, done), "nickname": member}}
    return out


@router.get("/career")
def get_career(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return _out(db, user)


@router.post("/career")
def make_plan(body: PlanIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    text, skills, exp = _facts(db, user)
    if not text:
        raise HTTPException(422, "Upload your resume first.")
    target = career.role_target(" ".join(body.role.split()), body.job_description)
    if not target:
        raise HTTPException(422, "Choose a role from the list, or paste a job description that names at least 3 skills.")
    cp = _plan(db, user)
    learned = _learned(cp) if cp else set()
    same = bool(cp and cp.target["role"].lower() == target["role"].lower() and cp.level == body.level)
    a = career.analyse(text, target, body.level, skills, exp, learned)
    plan = career.build_plan(target, a, body.hours, body.weeks, date.today())
    if not cp:
        cp = CareerPlan(user_id=user.id)
        db.add(cp)
    if not same or not cp.start_score:
        cp.start_score = a["score"]
    keep = set(cp.done or []) & career.task_ids(plan)
    cp.target, cp.level, cp.hours, cp.weeks, cp.plan, cp.score = target, body.level, body.hours, body.weeks, plan, a["score"]
    cp.done, cp.learned = sorted(k for k in keep if not k.startswith("finish:")), sorted(learned)
    db.commit()
    return _out(db, user)


@router.put("/career/tasks/{task_id}")
def set_task(task_id: str, done: bool = Query(...), user: User = Depends(current_user), db: Session = Depends(get_db)):
    cp = _plan(db, user)
    if not cp or task_id not in career.task_ids(cp.plan):
        raise HTTPException(404, "That task is not in your plan any more. Reload the page.")
    now = set(cp.done or [])
    now = now | {task_id} if done else now - {task_id}
    cp.done = sorted(now)
    db.commit()
    return _out(db, user)


@router.post("/career/review")
def review(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """A written review by AI. The score never depends on it."""
    limit = int(os.getenv("AI_DAILY_LIMIT", "20"))
    cp, (text, _, _) = _plan(db, user), _facts(db, user)
    if not cp or not text:
        raise HTTPException(409, "Upload your resume and choose a target role first.")
    left = autopilot.ai_left(db, user.id, limit)
    if not left:
        raise HTTPException(429, f"Daily AI limit reached ({limit}). Try again tomorrow.")
    a = _refresh(db, user, cp)
    gaps = ", ".join(r["skill"] for r in a["core"] + a["extra"] if r["level"] == "missing") or "none"
    goal = f"Target role: {cp.target['role']}, {career.LEVELS[cp.level][0]}.\nSkills wanted: {', '.join(cp.target['core'] + cp.target['plus'])}.\nNot found on the resume: {gaps}."
    try:
        result = ai.run_task("career_review", text, goal)
    except ai.AIUnavailable as e:
        raise HTTPException(503, str(e))
    except Exception:
        raise HTTPException(502, "The AI service had a problem. Please try again.")
    db.add(AIUsage(user_id=user.id, task="career_review"))
    db.commit()
    return {"result": result, "remaining_today": left - 1}


# ---------- community ----------
@router.get("/community")
def community(role: str = Query(default="", max_length=80), sort: Literal["score", "gain"] = "score", user: User = Depends(current_user), db: Session = Depends(get_db)):
    mine = _plan(db, user)
    if mine:
        _refresh(db, user, mine)
    rows = db.execute(select(CommunityMember, CareerPlan).join(CareerPlan, CareerPlan.user_id == CommunityMember.user_id)).all()
    # Only these fields ever leave the server. No ids, emails, real names or resume details.
    people = [{"nickname": m.nickname, "role": c.target["role"], "level": c.level, "score": c.score, "gain": c.score - c.start_score,
               "weeks_done": career.weeks_done(c.plan, set(c.done or [])), "weeks": len(c.plan["weeks"]), "me": m.user_id == user.id} for m, c in rows]
    roles = sorted({p["role"] for p in people})
    shown = [p for p in people if not role or p["role"].lower() == role.lower()]
    shown.sort(key=lambda p: (-p[sort], -p["gain" if sort == "score" else "score"], p["nickname"].lower()))
    for p in shown:
        p["rank"] = 1 + sum(q[sort] > p[sort] for q in shown)
    top = shown[:100]
    top += [p for p in shown[100:] if p["me"]]
    return {
        "people": top, "count": len(shown), "roles": roles, "average": round(sum(p["score"] for p in shown) / len(shown)) if len(shown) >= SMALL_GROUP else None,
        "me": {"has_plan": bool(mine), "score": mine.score if mine else None, "role": mine.target["role"] if mine else None, "nickname": next((p["nickname"] for p in people if p["me"]), None)},
    }


@router.put("/community")
def join(body: JoinIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not _plan(db, user):
        raise HTTPException(409, "Make your career plan first, so there is a score to share.")
    key = body.nickname.lower()
    private = {re.sub(r"[^a-z0-9]", "", x.lower()) for x in (user.name, user.email.split("@")[0])} - {""}
    if re.sub(r"[^a-z0-9]", "", key) in private:
        raise HTTPException(422, "That matches your real name or email. Choose a nickname that does not identify you.")
    m = db.scalar(select(CommunityMember).where(CommunityMember.user_id == user.id)) or CommunityMember(user_id=user.id)
    m.nickname, m.nickname_key = body.nickname, key
    db.add(m)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "That nickname is taken. Try another one.")
    return {"nickname": body.nickname}


@router.delete("/community", status_code=204)
def leave(user: User = Depends(current_user), db: Session = Depends(get_db)):
    m = db.scalar(select(CommunityMember).where(CommunityMember.user_id == user.id))
    if m:
        db.delete(m)
        db.commit()
