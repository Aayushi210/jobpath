from urllib.parse import quote_plus


def _slug(text: str) -> str:
    return "-".join(text.lower().replace("/", " ").split())


def build_links(role: str, location: str = "", remote: bool = False, experience_years: int | None = None) -> list[dict]:
    """Pre-filled search URLs for popular job portals. These are search shortcuts, not scraped listings."""
    role = role.strip()
    loc = "Remote" if remote and not location else location.strip()
    q = quote_plus(role)
    l = quote_plus(loc)
    exp_part = f"&experience={experience_years}" if experience_years is not None else ""
    naukri_path = f"{_slug(role)}-jobs" + (f"-in-{_slug(loc)}" if loc and loc.lower() != "remote" else "")
    naukri = f"https://www.naukri.com/{naukri_path}"
    if experience_years is not None:
        naukri += f"?experience={experience_years}"
    remote_q = quote_plus(f"{role} remote")
    return [
        {"site": "LinkedIn", "url": f"https://www.linkedin.com/jobs/search/?keywords={q}&location={l}" + ("&f_WT=2" if remote else "") + "&sortBy=DD"},
        {"site": "Naukri", "url": naukri},
        {"site": "Indeed India", "url": f"https://in.indeed.com/jobs?q={q}&l={l}&sort=date"},
        {"site": "Foundit", "url": f"https://www.foundit.in/srp/results?query={q}&locations={l}"},
        {"site": "Glassdoor", "url": f"https://www.glassdoor.co.in/Job/jobs.htm?sc.keyword={q}&locKeyword={l}"},
        {"site": "Instahyre", "url": f"https://www.instahyre.com/search-jobs/?search={q}"},
        {"site": "Wellfound (startups)", "url": f"https://wellfound.com/role/l/{_slug(role)}/{_slug(loc) if loc else 'india'}"},
        {"site": "Google Jobs", "url": f"https://www.google.com/search?q={quote_plus(role + ' jobs ' + loc)}&ibp=htl;jobs"},
        {"site": "X-ray: LinkedIn posts hiring", "url": f"https://www.linkedin.com/search/results/content/?keywords={quote_plus('hiring ' + role + ' ' + loc)}&sortBy=%22date_posted%22"},
        {"site": "Remote boards (remoteok)", "url": f"https://remoteok.com/remote-{_slug(role)}-jobs"} if remote else None,
    ]


def clean_links(role: str, location: str = "", remote: bool = False, experience_years: int | None = None) -> list[dict]:
    return [x for x in build_links(role, location, remote, experience_years) if x]
