"""Career navigator: compares a resume with a target role, scores it, and builds a week-by-week plan.

Pure functions with no database or AI, so the same resume always gets the same score and every point can be explained."""
import re
from datetime import date, timedelta

from .learning import CATALOGUE, FIRST, IMPLIES
from .skills import ROLES, _pattern, SKILLS, find_skills

LEVELS = {"entry": ("Entry level (0–1 years)", 0), "mid": ("Mid level (2–4 years)", 2), "senior": ("Senior (5+ years)", 5)}
# How much a skill counts, by the evidence for it.
CREDIT = {"shown": 1.0, "project": 0.8, "listed": 0.6, "related": 0.6, "missing": 0.0}
WEIGHTS = {"core": 50, "extra": 20, "experience": 10, "resume": 20}
EXTRAS_COUNTED = 4

VERBS = r"\b(built|build|developed|designed|led|created|improved|reduced|increased|launched|automated|delivered|managed|implemented|deployed|migrated|optimi[sz]ed|wrote|trained|analy[sz]ed|resolved|integrated|architected|mentored|organi[sz]ed|negotiated|achieved|grew|handled|coordinated|prepared|taught|sold|recruited)\b"
SKILL_HEAD = re.compile(r"^\W*(technical |key |core |other |it |professional )?(skills?|technologies|tools|tech stack|competenc(y|ies)|expertise)( (set|summary|and tools|& tools))?\s*(:|$)", re.I)
OTHER_HEAD = re.compile(r"^\W*((work |professional |employment |relevant )?(experience|history)|projects?|(personal|academic|key) projects?|education|certifications?|achievements?|awards?|summary|profile|objective|languages|interests|publications)\s*:?\s*$", re.I)


def role_target(role: str, job_description: str = "") -> dict | None:
    """The skills to aim for: from a pasted job description when it names enough of them, otherwise from the role list."""
    known = next((r for r in ROLES if role.lower() in [t.lower() for t in r["titles"]]), None)
    asked = find_skills(job_description)
    if len(asked) >= 3:
        def first_seen(s):
            hits = [m.start() for a in SKILLS[s] if (m := _pattern(a).search(job_description))]
            return min(hits)
        in_core = set(known["core"]) if known else set()
        # Skills central to the role come first, then the order the employer wrote them in.
        asked = sorted(asked, key=lambda s: (s not in in_core, first_seen(s)))
        return {"role": role, "core": asked[:5], "plus": asked[5:14], "from_job": True}
    if known:
        return {"role": role, "core": known["core"], "plus": known["plus"], "from_job": False}
    return None


def _lines(text: str) -> list[str]:
    """Joins lines that a PDF wrapped in the middle of a sentence."""
    out: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if out and line[0].islower() and not SKILL_HEAD.match(out[-1]) and not OTHER_HEAD.match(out[-1]):
            out[-1] += " " + line
        else:
            out.append(line)
    return out


def read_skills(text: str, profile_skills: list[str] = ()) -> dict[str, dict]:
    """Finds each skill and the best evidence for it: used in a sentence about real work, or only listed."""
    text = re.sub(r"\S+\.(?:com|in|io|org|net)/\S*", " ", text)
    found: dict[str, dict] = {s: {"level": "listed", "why": "Listed in your JobPath profile"} for s in profile_skills if s in SKILLS}
    in_skills = False
    for line in _lines(text):
        if SKILL_HEAD.match(line):
            in_skills = True
        elif OTHER_HEAD.match(line):
            in_skills = False
        words = len(line.split())
        is_list = line.count(",") + line.count("|") + line.count("•") > words / 3.5
        used = not in_skills and words >= 6 and not is_list and re.search(VERBS, line, re.I)
        for s in find_skills(line):
            if used:
                if found.get(s, {}).get("level") != "shown":
                    found[s] = {"level": "shown", "why": line[:160] + ("…" if len(line) > 160 else "")}
            elif s not in found or found[s]["why"].startswith("Listed in your JobPath"):
                found[s] = {"level": "listed", "why": "Named on your resume, but not tied to work you did"}
    for s in list(found):
        for other in IMPLIES.get(s, []):
            found.setdefault(other, {"level": "related", "why": f"Suggested by your {s} experience"})
    return found


def resume_checks(text: str) -> list[dict]:
    lines = _lines(text)
    words = len(text.split())
    numbers = sum(bool(re.search(VERBS, x, re.I) and re.search(r"\d+\s*(%|\+|x\b|k\b|lakh|crore|hours?|days?|users?|customers?|clients?|people|members)|[₹$€£]\s*\d", x, re.I)) for x in lines)
    verbs = sum(bool(re.search(VERBS, x, re.I)) for x in lines)
    contact = bool(re.search(r"[\w.+-]+@[\w-]+\.\w+", text)) and bool(re.search(r"(?<!\d)(?:\+?\d[ -]?){10,13}(?!\d)", text))
    link = bool(re.search(r"(linkedin|github|gitlab|behance|dribbble|medium)\.com/|portfolio", text, re.I))
    return [
        {"id": "contact", "label": "Email and phone number", "ok": contact, "tip": "Put your email and phone number at the top."},
        {"id": "link", "label": "Link to LinkedIn, GitHub or a portfolio", "ok": link, "tip": "Add at least one link where an employer can see your work."},
        {"id": "actions", "label": "Lines that say what you did", "ok": verbs >= 4, "tip": f"Start at least 4 lines with an action such as built, led or reduced. Found {verbs}."},
        {"id": "numbers", "label": "Results with numbers", "ok": numbers >= 2, "tip": f"Give at least 2 results a number, such as time saved or people served. Found {numbers}."},
        {"id": "length", "label": "One to two pages long", "ok": 200 <= words <= 1100, "tip": f"Aim for 200 to 1,100 words. Yours has about {words}."},
    ]


def years_of(text: str, answer: str = "") -> float:
    for source in (answer, text):
        m = re.search(r"(\d{1,2}(?:\.\d+)?)" if source is answer else r"(\d{1,2}(?:\.\d+)?)\s*\+?\s*(?:years|yrs)", source or "", re.I)
        if m and float(m.group(1)) <= 50:
            return float(m.group(1))
    return 0.0


def analyse(text: str, target: dict, level: str, profile_skills: list[str] = (), experience: str = "", learned: set[str] = frozenset()) -> dict:
    """`learned` holds skills whose mini project the user has finished in the plan."""
    have = read_skills(text, profile_skills)
    for s in learned:
        if CREDIT[have.get(s, {}).get("level", "missing")] < CREDIT["project"]:
            have[s] = {"level": "project", "why": "You finished the mini project. Add it to your resume to get full credit."}

    def rows(names):
        out = []
        for s in names:
            e = have.get(s, {"level": "missing", "why": "Not found on your resume"})
            out.append({"skill": s, **e, "credit": CREDIT[e["level"]]})
        return out

    core, extra = rows(target["core"]), rows(target["plus"])
    counted = min(EXTRAS_COUNTED, len(extra))
    best = sorted((r["credit"] for r in extra), reverse=True)[:counted]
    checks = resume_checks(text)
    years, need = years_of(text, experience), LEVELS[level][1]
    share = {
        "core": sum(r["credit"] for r in core) / len(core),
        "extra": sum(best) / counted if counted else 1.0,
        "experience": min(1.0, years / need) if need else 1.0,
        "resume": sum(c["ok"] for c in checks) / len(checks),
    }
    labels = {"core": "Must-have skills", "extra": f"Extra skills (best {counted} count)", "experience": "Experience for this level", "resume": "Resume quality"}
    parts = [{"id": k, "label": labels[k], "points": round(share[k] * w), "max": w} for k, w in WEIGHTS.items()]
    return {"score": sum(p["points"] for p in parts), "parts": parts, "core": core, "extra": extra, "checks": checks, "years": years, "years_needed": need,
            "other_skills": sorted(set(have) - set(target["core"]) - set(target["plus"]) - {s for s, e in have.items() if e["level"] == "related"})}


# ---------- weekly plan ----------
def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("+", "p").replace("#", "sharp").replace(".net", "dotnet")).strip("-")


def _ordered(names: list[str]) -> list[str]:
    """Keeps the given order, but moves a skill's groundwork in front of it."""
    out: list[str] = []

    def add(s, path=()):
        for f in FIRST.get(s, []):
            if f in names and f not in path:
                add(f, (*path, s))
        if s not in out:
            out.append(s)
    for n in names:
        add(n)
    return out


def _skill_tasks(skill: str, level: str) -> list[dict]:
    c, sid = CATALOGUE[skill], _slug(skill)
    project = {"id": f"{sid}:project", "kind": "project", "skill": skill, "title": c["project"]["title"], "detail": c["project"]["build"], "resources": []}
    if level != "missing":
        # Already known: refresh quickly and spend the time proving it.
        return [
            {"id": f"{sid}:refresh", "kind": "learn", "skill": skill, "title": f"Close the gaps in {skill}", "detail": "Check yourself on: " + "; ".join(c["topics"]) + ".", "hours": max(1, round(c["hours"] * .15)), "resources": c["resources"]},
            {**project, "hours": max(2, round(c["hours"] * .35))},
        ]
    each = max(1, round(c["hours"] * .6 / 4))
    return [{"id": f"{sid}:{i}", "kind": "learn", "skill": skill, "title": t, "detail": "", "hours": each, "resources": c["resources"]} for i, t in enumerate(c["topics"], 1)] + [{**project, "hours": max(2, round(c["hours"] * .4))}]


def _finish_tasks(role: str, checks: list[dict], projects: bool) -> list[dict]:
    fixes = [c["tip"] for c in checks if not c["ok"]]
    add = "Add each finished mini project with what you built, the tools and one result. " if projects else ""
    return [
        {"id": "finish:resume", "kind": "resume", "skill": "", "title": "Update your resume and upload it again", "detail": add + " ".join(fixes), "hours": 2, "resources": []},
        {"id": "finish:interview", "kind": "practice", "skill": "", "title": f"Practise {role} interview questions", "detail": "Answer out loud. For every project, explain the problem, your choices, the result and what you would change.", "hours": 2, "resources": []},
        {"id": "finish:apply", "kind": "practice", "skill": "", "title": "Apply to 5 well-matched jobs", "detail": "Use the JobPath board and tailor each application.", "hours": 1, "resources": []},
    ]


def build_plan(target: dict, analysis: dict, hours: int, weeks: int, start: date) -> dict:
    """Fits the most useful learning into the time the user has. Whatever does not fit is reported, not hidden."""
    level = {r["skill"]: r["level"] for r in analysis["core"] + analysis["extra"]}
    core_gaps = [r["skill"] for r in analysis["core"] if r["level"] == "missing"]
    core_weak = [r["skill"] for r in analysis["core"] if r["level"] in ("listed", "related")]
    strong = sum(r["credit"] >= CREDIT["project"] for r in analysis["extra"])
    extra_need = max(0, min(EXTRAS_COUNTED, len(analysis["extra"])) - strong)
    # Half-known extras are the quickest to finish, so they go first.
    extras = sorted((r["skill"] for r in analysis["extra"] if r["credit"] < CREDIT["project"]), key=lambda s: level[s] == "missing")[:extra_need]

    budget = hours * weeks - 5
    chosen, later, used = [], [], 0
    for s in core_gaps + core_weak + extras:
        cost = sum(t["hours"] for t in _skill_tasks(s, level[s]))
        # The most important gap always gets in, even when the time is short.
        if used + cost <= budget or not chosen:
            chosen.append(s)
            used += cost
        else:
            later.append({"skill": s, "hours": cost})

    tasks = [t for s in _ordered(chosen) for t in _skill_tasks(s, level[s])]
    finish = _finish_tasks(target["role"], analysis["checks"], bool(chosen))
    out, week, room = [], [], hours

    def close():
        nonlocal week, room
        if week:
            out.append(week)
        week, room = [], hours

    for t in tasks + finish:
        left, part, pieces = t["hours"], 1, []
        while left > 0:
            if room <= 0:
                close()
            take = min(left, room)
            # Avoids leaving a one-hour stub when the rest would fit in the next week.
            if take < left and take < 2 and week:
                close()
                continue
            pieces.append({**t, "hours": take, "part": part})
            week.append(pieces[-1])
            left, room, part = left - take, room - take, part + 1
        if len(pieces) > 1:
            for p in pieces:
                p["id"], p["title"] = f"{t['id']}:{p['part']}", f"{t['title']} (part {p['part']} of {len(pieces)})"
    close()

    result = []
    for i, ts in enumerate(out):
        skills = list(dict.fromkeys(t["skill"] for t in ts if t["skill"]))
        title = " and ".join(skills[:2]) + (f" + {len(skills) - 2} more" if len(skills) > 2 else "") if skills else "Get ready to apply"
        first = start + timedelta(weeks=i)
        result.append({"n": i + 1, "title": title, "starts": first.isoformat(), "ends": (first + timedelta(days=6)).isoformat(), "hours": sum(t["hours"] for t in ts),
                       "tasks": [{k: v for k, v in t.items() if k != "part"} for t in ts]})
    return {"weeks": result, "later": later, "skills": _ordered(chosen), "over": len(result) > weeks}


def finished_skills(plan: dict, done: set[str]) -> set[str]:
    """Skills whose mini project is fully ticked off, including projects split over several weeks."""
    parts: dict[str, list[str]] = {}
    for w in plan.get("weeks", []):
        for t in w["tasks"]:
            if t["kind"] == "project":
                parts.setdefault(t["skill"], []).append(t["id"])
    return {s for s, ids in parts.items() if all(i in done for i in ids)}


def task_ids(plan: dict) -> set[str]:
    return {t["id"] for w in plan.get("weeks", []) for t in w["tasks"]}


def weeks_done(plan: dict, done: set[str]) -> int:
    return sum(all(t["id"] in done for t in w["tasks"]) for w in plan.get("weeks", []))
