"""Decides whether a job fits a user's rules, and explains why in words the board can show."""
import re

from .skills import find_skills, titles_for

GENERIC = {"engineer", "developer", "manager", "analyst", "executive", "specialist", "associate", "consultant", "designer", "software"}
NOISE = {"senior", "junior", "sr", "jr", "lead", "staff", "principal", "the", "and", "of", "for", "a", "in", "i", "ii", "iii", "remote", "m", "f", "d", "w", "x"}
SAME = {"genai": "ai", "ml": "ml", "llm": "ai", "agentic": "ai", "dev": "developer", "front": "frontend", "back": "backend"}

COUNTRY = {
    "India": ("INR", "in", ["india", "apac", "asia"]), "United States": ("USD", "us", ["usa", "united states", "north america", "u.s."]),
    "United Kingdom": ("GBP", "gb", ["uk", "united kingdom", "europe", "emea"]), "United Arab Emirates": ("AED", None, ["uae", "united arab emirates", "emea", "middle east"]),
    "Canada": ("CAD", "ca", ["canada", "north america"]), "Germany": ("EUR", "de", ["germany", "deutschland", "europe", "emea", "dach"]),
    "Singapore": ("SGD", "sg", ["singapore", "apac", "asia"]), "Australia": ("AUD", "au", ["australia", "apac", "oceania"]),
    "Netherlands": ("EUR", "nl", ["netherlands", "europe", "emea"]),
}
OPEN_TO_ALL = ("anywhere", "worldwide", "global", "international")
CITY_ALIAS = {"bengaluru": "bangalore", "gurugram": "gurgaon", "mumbai": "bombay", "delhi": "ncr", "chennai": "madras"}


def _tokens(title: str) -> set[str]:
    words = re.findall(r"[a-z0-9+#.]+", title.lower().replace("full stack", "fullstack").replace("generative ai", "ai").replace("machine learning", "ml").replace("front-end", "frontend").replace("back-end", "backend"))
    return {SAME.get(w.strip("."), w.strip(".")) for w in words} - NOISE - {""}


def title_fit(job_title: str, roles: list[str]) -> float:
    job = _tokens(job_title)
    best = 0.0
    for role in roles:
        for t in titles_for(role):
            want = _tokens(t)
            spec, gen = want - GENERIC, want & GENERIC
            s = len(spec & job) / len(spec) if spec else 0
            g = (1 if gen & job else 0) if gen else s
            best = max(best, (0.75 * s + 0.25 * g) if spec else 0.6 * g)
    return best


def min_years_asked(text: str) -> float | None:
    """Lowest experience figure asked for, e.g. '3-5 years' -> 3, 'minimum 6+ years of experience' -> 6."""
    vals = []
    for m in re.finditer(r"(\d{1,2})(?:\.\d)?\s*(?:\+|plus)?\s*(?:(?:-|–|to)\s*\d{1,2}\s*\+?\s*)?(?:years|yrs|year)\b", text, re.I):
        near = text[max(0, m.start() - 40):m.end() + 60].lower()
        # "20 years in business" is about the company, not the candidate.
        if "exp" in near and int(m.group(1)) <= 25:
            vals.append(int(m.group(1)))
    # The headline requirement is normally the largest "minimum"; others are per-skill figures.
    return max(vals) if vals else None


def _has(place: str, text: str) -> bool:
    return bool(re.search(r"(?<![a-z])" + re.escape(place.lower()) + r"(?![a-z])", text.lower()))


def location_ok(job: dict, rules: dict) -> tuple[bool, str]:
    loc = (job.get("location") or "").strip()
    country = rules.get("country") or "India"
    names = COUNTRY.get(country, (None, None, [country.lower()]))[2]
    cities = [c for c in rules.get("cities", []) if c]
    in_city = any(_has(c, loc) or (CITY_ALIAS.get(c.lower()) and _has(CITY_ALIAS[c.lower()], loc)) for c in cities)
    in_country = any(_has(n, loc) for n in names) or job.get("country") == country
    if job.get("remote"):
        if "remote" not in rules.get("modes", []) and not in_city:
            return False, "remote, and you want office or hybrid"
        bare = re.sub(r"\b(remote|fully|100%)\b|[()\-,]", "", loc, flags=re.I).strip()
        if not bare or in_country or in_city or any(w in loc.lower() for w in OPEN_TO_ALL):
            return True, ""
        return False, f"remote, but not open to {country}"
    if "onsite" not in rules.get("modes", []):
        return False, "office job, and you want remote"
    if in_city or (in_country and (rules.get("anywhere") or not cities)):
        return True, ""
    return False, "in a place you did not choose"


def evaluate(job: dict, skills: list[dict], roles: list[str], rules: dict) -> dict:
    """job: title, company, location, country, remote, description, salary_min/max, currency"""
    names = [s["name"] for s in skills]
    text = f"{job['title']}\n{job.get('description', '')}\n{' '.join(job.get('tags') or [])}"
    asked = find_skills(text, names)
    matched = [s for s in asked if s in names]
    missing = [s for s in asked if s not in names]
    t = title_fit(job["title"], roles)
    ratio = len(matched) / len(asked) if asked else 0.4
    score = round(100 * (0.45 * t + 0.55 * ratio))
    years = min_years_asked(text)
    cur = COUNTRY.get(rules.get("country") or "India", ("INR",))[0]
    top_pay = job.get("salary_max") or job.get("salary_min")
    notes, blocked = [], None

    blocked_words = [w for w in rules.get("exclude", []) if w and (_has(w, job["title"]) or _has(w, job.get("company", "")))]
    loc_ok, loc_why = location_ok(job, rules)
    if blocked_words:
        blocked = "on your exclude list"
    elif not loc_ok:
        blocked = loc_why
    elif years is not None and rules.get("max_years") is not None and years > rules["max_years"]:
        blocked = "asks for more experience than your limit"
    elif rules.get("min_salary") and top_pay and job.get("currency") == cur and top_pay < rules["min_salary"]:
        blocked = "pays less than your minimum"
    elif t < 0.5:
        blocked = "not one of your roles"
    elif score < rules.get("min_score", 50):
        blocked = "too few of your skills"

    if years is None:
        notes.append("Experience needed is not stated")
    if rules.get("min_salary") and (not top_pay or job.get("currency") != cur):
        notes.append("Pay is not stated" if not top_pay else f"Pay is in {job.get('currency') or 'another currency'}, so your minimum was not checked")
    return {"score": score, "matched": matched, "missing": missing, "years": years, "notes": notes, "blocked": blocked}
