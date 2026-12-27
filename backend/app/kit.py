"""Everything a user needs to fill in one application: cover letter and ready answers."""
from .models import Application, HuntProfile, User

# key, label shown in setup, label an employer would use, required
QUESTIONS = [
    ("phone", "Phone number", "Phone number", True),
    ("city", "City you live in now", "Current location", True),
    ("experience", "Total work experience, in years", "Total experience (years)", True),
    ("current_title", "Current or last job title", "Current designation", True),
    ("current_company", "Current or last company", "Current company", False),
    ("education", "Highest education", "Highest education", True),
    ("notice", "Notice period", "Notice period", True),
    ("current_pay", "Current yearly pay", "Current CTC", False),
    ("expected_pay", "Expected yearly pay", "Expected CTC", True),
    ("relocate", "Would you relocate?", "Willing to relocate", True),
    ("authorised", "Do you have the right to work in the country you are applying in?", "Authorised to work", True),
    ("linkedin", "LinkedIn link", "LinkedIn profile", False),
    ("portfolio", "GitHub or portfolio link", "Portfolio", False),
    ("reason", "Why do you want to change jobs?", "Reason for change", False),
    ("proof", "One piece of work you are proud of, in 2 or 3 sentences", "Tell us about a project you are proud of", False),
]


def answers_for(user: User, p: HuntProfile, a: Application) -> list[dict]:
    ans = p.answers or {}
    out = [{"q": "Full name", "a": user.name}, {"q": "Email", "a": user.email}]
    out += [{"q": label, "a": str(ans.get(k, "") or "")} for k, _, label, req in QUESTIONS if ans.get(k) or req]
    years = {s["name"]: s.get("years") for s in p.skills or []}
    for s in (a.match or {}).get("matched", []):
        out.append({"q": f"Years of experience in {s}", "a": f"{years[s]:g}" if years.get(s) else ""})
    return out


def _join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def basic_letter(user: User, p: HuntProfile, a: Application) -> str:
    """A plain letter built only from saved facts. Used when there is no AI key, or until the AI version is ready."""
    ans = p.answers or {}
    matched = (a.match or {}).get("matched", [])[:5]
    intro = f"I would like to apply for the {a.role} role."
    if ans.get("current_title"):
        where = f" at {ans['current_company']}" if ans.get("current_company") else ""
        intro += f" My current or most recent role is {ans['current_title']}{where}" + (f", and I have {ans['experience']} years of experience" if ans.get("experience") else "") + "."
    fit = f"Your job description asks for {_join(matched)}, which I have worked with." if matched else ""
    close = [f"My notice period: {ans['notice'].lower()}." if ans.get("notice") else "", "I would be glad to talk about the role."]
    sign = [x for x in [user.name, ans.get("phone"), user.email, ans.get("linkedin"), ans.get("portfolio")] if x]
    parts = [f"Dear {a.company} hiring team," if a.company != "Company not named" else "Dear hiring team,", intro, " ".join(x for x in [fit, ans.get("proof", "")] if x), " ".join(x for x in close if x), "Regards,\n" + "\n".join(sign)]
    return "\n\n".join(x for x in parts if x)
