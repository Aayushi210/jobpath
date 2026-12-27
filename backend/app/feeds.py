"""Job sources with official public APIs. Results are cached in the database so many users share one fetch."""
import html
import os
import re
from datetime import datetime, timedelta, timezone

import httpx
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from .matching import COUNTRY
from .models import FeedFetch, Job

HOURLY = timedelta(hours=1)
SLOW = timedelta(hours=12)  # Adzuna's free tier is limited, so keyword searches are refreshed twice a day


def clean(text: str) -> str:
    text = re.sub(r"(?is)<(script|style).*?</\1>", " ", text or "")
    text = re.sub(r"(?i)<li[^>]*>", "\n- ", text)
    text = re.sub(r"(?i)</?(p|div|br|ul|ol|h[1-6]|tr)[^>]*>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", "", html.unescape(text)))
    text = re.sub(r"[ \t\xa0]+", " ", text)
    return re.sub(r"\s*\n\s*(\n\s*)*", "\n", text).strip()[:20000]


def _num(v):
    try:
        return float(v) or None
    except (TypeError, ValueError):
        return None


def when(v) -> datetime | None:
    """Posting time as UTC. Accepts ISO text or a Unix timestamp; text without a zone is read as UTC."""
    try:
        d = datetime.fromtimestamp(v, timezone.utc) if isinstance(v, (int, float)) else datetime.fromisoformat(str(v).strip())
    except (ValueError, OverflowError, OSError):
        return None
    d = d.astimezone(timezone.utc).replace(tzinfo=None) if d.tzinfo else d
    return min(d, datetime.utcnow())


def parse_jobicy(data: dict) -> list[dict]:
    out = []
    for j in data.get("jobs", []):
        yearly = (j.get("salaryPeriod") or "yearly").lower() in ("yearly", "annual", "year")
        out.append(dict(
            source="Jobicy", external_id=str(j["id"]), title=clean(j["jobTitle"]), company=clean(j.get("companyName", "")),
            location=clean(j.get("jobGeo", "")) or "Anywhere", country="", remote=True, url=j["url"], description=clean(j.get("jobDescription") or j.get("jobExcerpt", "")),
            tags=[], salary_min=_num(j.get("salaryMin")) if yearly else None, salary_max=_num(j.get("salaryMax")) if yearly else None, currency=j.get("salaryCurrency") or "", posted_at=when(j.get("pubDate")),
        ))
    return out


def parse_arbeitnow(data: dict) -> list[dict]:
    return [dict(
        source="Arbeitnow", external_id=j["slug"], title=clean(j["title"]), company=clean(j.get("company_name", "")), location=clean(j.get("location", "")), country="",
        remote=bool(j.get("remote")), url=j["url"], description=clean(j.get("description", "")), tags=list(j.get("tags") or []), salary_min=None, salary_max=None, currency="", posted_at=when(j.get("created_at")),
    ) for j in data.get("data", [])]


def parse_adzuna(data: dict, country: str) -> list[dict]:
    out = []
    for j in data.get("results", []):
        guessed = str(j.get("salary_is_predicted", "0")) == "1"
        text = f"{j.get('title', '')} {j.get('description', '')}"
        out.append(dict(
            source="Adzuna", external_id=str(j["id"]), title=clean(j["title"]), company=clean((j.get("company") or {}).get("display_name", "")) or "Company not named",
            location=clean((j.get("location") or {}).get("display_name", "")), country=country, remote=bool(re.search(r"\b(remote|work from home|wfh)\b", text, re.I)),
            url=j["redirect_url"], description=clean(j.get("description", "")), tags=[], salary_min=None if guessed else _num(j.get("salary_min")),
            salary_max=None if guessed else _num(j.get("salary_max")), currency=COUNTRY[country][0], posted_at=when(j.get("created")),
        ))
    return out


def get_json(url: str, params: dict | None = None) -> dict:
    r = httpx.get(url, params=params, timeout=20, follow_redirects=True, headers={"User-Agent": "JobPath/2.0 (job search assistant)"})
    r.raise_for_status()
    return r.json()


def _store(db: Session, jobs: list[dict]):
    now = datetime.utcnow()
    for j in jobs:
        if not j["url"].startswith(("https://", "http://")) or not j["title"]:
            continue
        row = db.scalar(select(Job).where(Job.source == j["source"], Job.external_id == j["external_id"][:200]))
        if not row:
            row = Job()
            db.add(row)
        for k, v in j.items():
            setattr(row, k, v)
        row.external_id, row.title, row.company, row.location = j["external_id"][:200], j["title"][:160], j["company"][:160] or "Company not named", j["location"][:160]
        row.fetched_at = now
        db.flush()


def _fetch(db: Session, key: str, every: timedelta, load) -> str:
    """Returns 'ok' or 'failed'. A failed fetch is retried after 10 minutes, not on every click."""
    mark = db.scalar(select(FeedFetch).where(FeedFetch.key == key))
    if mark and mark.fetched_at > datetime.utcnow() - (every if mark.ok else timedelta(minutes=10)):
        return "ok" if mark.ok else "failed"
    if not mark:
        mark = FeedFetch(key=key)
        db.add(mark)
    try:
        jobs = load()
        _store(db, jobs)
        mark.ok = True
    except (httpx.HTTPError, ValueError, KeyError, TypeError) as e:
        print(f"[feeds] {key} failed: {type(e).__name__}")  # no URL: Adzuna keys travel in the query string
        mark.ok = False
    mark.fetched_at = datetime.utcnow()
    db.commit()
    return "ok" if mark.ok else "failed"


def refresh(db: Session, roles: list[str], country: str) -> list[dict]:
    db.execute(delete(Job).where(Job.fetched_at < datetime.utcnow() - timedelta(days=21)))
    db.commit()
    out = [
        {"name": "Jobicy", "status": _fetch(db, "jobicy", HOURLY, lambda: parse_jobicy(get_json("https://jobicy.com/api/jobs", {"count": 200})))},
        {"name": "Arbeitnow", "status": _fetch(db, "arbeitnow", HOURLY, lambda: parse_arbeitnow(get_json("https://www.arbeitnow.com/api/job-board-api")))},
    ]
    app_id, app_key = os.getenv("ADZUNA_APP_ID"), os.getenv("ADZUNA_APP_KEY")
    code = COUNTRY.get(country, (None, None))[1]
    if not (app_id and app_key):
        out.append({"name": "Adzuna", "status": "off"})
    elif code:
        states = [_fetch(db, f"adzuna:{code}:{role.lower()}"[:200], SLOW, lambda role=role: parse_adzuna(get_json(
            f"https://api.adzuna.com/v1/api/jobs/{code}/search/1",
            {"app_id": app_id, "app_key": app_key, "what": role, "results_per_page": 50, "max_days_old": 7, "sort_by": "date"}), country)) for role in roles[:5]]
        out.append({"name": "Adzuna", "status": "ok" if "ok" in states else "failed"})
    return out
