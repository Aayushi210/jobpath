"""Finds jobs that fit a user's rules and puts them in To do with the application prepared.
It never submits anything: the user opens the employer's page and applies."""
import threading
import time
from collections import Counter
from datetime import datetime, timedelta

from sqlalchemy import func, or_, select, update
from sqlalchemy.orm import Session

from . import ai, feeds
from .db import SessionLocal
from .kit import basic_letter
from .matching import evaluate
from .models import AIUsage, Application, HuntProfile, Job, Resume, User

EVERY = timedelta(hours=6)
AI_LETTERS_PER_RUN = 5


def ai_left(db: Session, user_id: int, limit: int) -> int:
    since = datetime.utcnow() - timedelta(days=1)
    used = db.scalar(select(func.count()).select_from(AIUsage).where(AIUsage.user_id == user_id, AIUsage.created_at >= since)) or 0
    return max(0, limit - used)


def job_dict(j: Job) -> dict:
    return {k: getattr(j, k) for k in ("title", "company", "location", "country", "remote", "description", "tags", "salary_min", "salary_max", "currency")}


def run(db: Session, user: User, p: HuntProfile) -> dict:
    p.last_run_at = datetime.utcnow()
    db.commit()
    rules = p.rules or {}
    sources = feeds.refresh(db, p.roles or [], rules.get("country") or "India")
    mine = db.execute(select(Application.job_key, Application.company, Application.role).where(Application.user_id == user.id)).all()
    keys = {m[0] for m in mine if m[0]}
    pairs = {(m[1].lower(), m[2].lower()) for m in mine}
    today = datetime.utcnow() - timedelta(days=1)
    added_today = db.scalar(select(func.count()).select_from(Application).where(Application.user_id == user.id, Application.job_key != "", Application.created_at >= today)) or 0
    room = max(0, rules.get("per_day", 15) - added_today)

    hours = rules.get("max_age_hours") or 24
    oldest = datetime.utcnow() - timedelta(hours=hours)
    fits, skipped, checked = [], Counter(), 0
    for j in db.scalars(select(Job)):
        # Adzuna rows come from a search in one country and are only meant for people looking there.
        if j.country and j.country != (rules.get("country") or "India"):
            continue
        key = f"{j.source}:{j.external_id}"
        if key in keys or (j.company.lower(), j.title.lower()) in pairs:
            continue
        checked += 1
        if not j.posted_at:
            skipped["with no posting date"] += 1
            continue
        if j.posted_at < oldest:
            skipped[f"posted more than {'24 hours' if hours == 24 else f'{hours // 24} days'} ago"] += 1
            continue
        m = evaluate(job_dict(j), p.skills or [], p.roles or [], rules)
        if m["blocked"]:
            skipped[m["blocked"]] += 1
        else:
            pairs.add((j.company.lower(), j.title.lower()))
            fits.append((m, j, key))
    fits.sort(key=lambda x: -x[0]["score"])
    for m, j, key in fits[:room]:
        a = Application(user_id=user.id, company=j.company, role=j.title, status="saved", url=j.url[:2000], location=j.location, source=j.source,
                        job_key=key, posted_at=j.posted_at, description=j.description, match={**m, "remote": j.remote, "salary_min": j.salary_min, "salary_max": j.salary_max, "currency": j.currency})
        a.cover_letter, a.letter_by = basic_letter(user, p, a), "basic"
        db.add(a)
    p.last_run = {"checked": checked, "added": len(fits[:room]), "held": len(fits[room:]), "skipped": skipped.most_common(6), "sources": sources}
    db.commit()
    return p.last_run


def write_letters(user_id: int, limit: int):
    """Replaces basic letters on the best new cards with AI ones. Leaves letters the user edited alone."""
    if not ai.available():
        return
    with SessionLocal() as db:
        resume = db.scalar(select(Resume.text).where(Resume.user_id == user_id))
        if not resume:
            return
        rows = db.scalars(select(Application).where(Application.user_id == user_id, Application.status == "saved", Application.letter_by == "basic", Application.description != "")).all()
        rows = sorted(rows, key=lambda a: -((a.match or {}).get("score", 0)))
        for a in rows[:min(AI_LETTERS_PER_RUN, ai_left(db, user_id, limit))]:
            before = a.cover_letter
            try:
                text = ai.run_task("cover_letter", resume, f"{a.role} at {a.company}\n{a.description}")
            except Exception as e:
                print(f"[autopilot] letter failed: {type(e).__name__}")
                return
            db.add(AIUsage(user_id=user_id, task="cover_letter"))
            # Only write if the letter is still the one we started from.
            db.execute(update(Application).where(Application.id == a.id, Application.cover_letter == before).values(cover_letter=text, letter_by="ai"))
            db.commit()


def tick(limit: int):
    """One pass over everyone who is due. Claiming the row first keeps several servers from doing the same user twice."""
    with SessionLocal() as db:
        due = datetime.utcnow() - EVERY
        cond = or_(HuntProfile.last_run_at.is_(None), HuntProfile.last_run_at < due)
        for pid in db.scalars(select(HuntProfile.id).where(HuntProfile.autopilot, HuntProfile.setup_done, cond)).all():
            claimed = db.execute(update(HuntProfile).where(HuntProfile.id == pid, cond).values(last_run_at=datetime.utcnow()).execution_options(synchronize_session=False)).rowcount
            db.commit()
            if not claimed:
                continue
            try:
                p = db.get(HuntProfile, pid, populate_existing=True)
                run(db, db.get(User, p.user_id), p)
                write_letters(p.user_id, limit)
            except Exception as e:
                db.rollback()
                print(f"[autopilot] profile {pid} failed: {type(e).__name__}: {e}")


def start(limit: int):
    def loop():
        while True:
            try:
                tick(limit)
            except Exception as e:
                print(f"[autopilot] {type(e).__name__}: {e}")
            time.sleep(600)
    threading.Thread(target=loop, daemon=True, name="autopilot").start()
