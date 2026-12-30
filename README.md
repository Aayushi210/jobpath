# JobPath 2

**Try the demo: https://aayushi210.github.io/jobpath/**. It runs in your browser with made-up jobs. Real job listings, accounts and AI writing need the full app below.

Finds jobs that fit your skills and rules, prepares each application, and tracks them on a To do / In progress / Finished board. You press Apply on the employer's page; JobPath never submits anything.

**Stack:** FastAPI + SQLAlchemy (SQLite by default), React (Vite), Claude API for AI writing (optional).

## Run it
The website is already built, so you only need Python 3.11+.
```bash
cd backend
pip install -r requirements.txt
export JWT_SECRET=$(python3 -c "import secrets;print(secrets.token_hex(32))")   # Windows PowerShell: $env:JWT_SECRET="any long random text"
uvicorn app.main:app --port 8000
```
Open http://localhost:8000. Keep the same `JWT_SECRET` between runs, or everyone is logged out.

To change the website: `cd frontend && npm install && npm run dev` (http://localhost:5173), then `npm run build`.
Docker: `docker build -t jobpath . && docker run -p 8000:8000 -e JWT_SECRET=... jobpath`.

## Settings (environment variables)
| Name | What it does |
|---|---|
| `JWT_SECRET` | Signs logins. Required for a public site. |
| `ADZUNA_APP_ID`, `ADZUNA_APP_KEY` | Turns on Adzuna, the source with jobs located in India. Register at https://developer.adzuna.com |
| `ANTHROPIC_API_KEY` | Turns on AI cover letters, resume suggestions and interview help. Without it, letters are built from the profile. |
| `ANTHROPIC_MODEL` | Default `claude-sonnet-5-6` |
| `AI_DAILY_LIMIT` | AI requests per person per day, default 20 |
| `AUTOPILOT` | `on` (default) searches every 6 hours for people who enabled it; `off` stops the schedule |
| `DATABASE_URL` | Default is a SQLite file. Use Postgres for a public site (also `pip install psycopg[binary]`). |

## Where jobs come from
- **Jobicy** (remote jobs) and **Arbeitnow** (mostly Germany): no key, refreshed at most hourly.
- **Adzuna**: needs a key. Each role is searched at most twice a day to stay inside a small quota.
- **LinkedIn, Naukri, Indeed and others**: not scraped. "Search job sites" opens your search there and "Add a job" brings a job onto the board.

Every card names its source and links to the original listing. Keep that, the sources ask for it. Check each source's terms before you charge money.

## How fresh the jobs are
By default only jobs posted in the last 24 hours are added (3 or 7 days can be chosen in Job rules). Autopilot runs every 6 hours, so nothing posted between two daily checks is missed. Jobs with no posting date are left out. The server has to be running for this to happen.

## How a job is chosen
`backend/app/matching.py`: a job must pass location, experience, pay and exclude rules, resemble one of the chosen roles, and reach the match level (45% title, 55% skills). Unstated pay or experience is noted on the card, not rejected.
Skills and roles live in `backend/app/skills.py`; add to those lists to cover more professions.

## Upgrading from JobPath 1
Point `DATABASE_URL` at the old database. New tables and columns are added at startup and existing applications appear on the board.

## The demo page
GitHub Pages serves `docs/`, a browser-only build with no server. After changing the frontend run `npm run build:demo` in `frontend`. After changing skills, roles, questions or the guide in the backend, run `python3 tools/export_demo_data.py` first.

## Tests
`cd backend && python3 -m pytest -q`

## Before you open it to the public
Resumes, phone numbers and pay are personal data: serve over HTTPS, encrypt the database disk, and publish a privacy policy. Still to add: email verification, password reset, and a shared rate limiter if you run several servers.
