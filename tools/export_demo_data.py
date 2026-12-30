"""Copies the skill, role, question and guide lists from the backend into the browser demo, so the two never drift apart.
Run from the project root: python3 tools/export_demo_data.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
from app import kit, matching, roadmap, skills  # noqa: E402

data = {
    "skills": skills.SKILLS, "roles": skills.ROLES, "questions": kit.QUESTIONS, "roadmap": roadmap.ROADMAP,
    "country": matching.COUNTRY, "generic": sorted(matching.GENERIC), "noise": sorted(matching.NOISE), "same": matching.SAME,
    "openToAll": matching.OPEN_TO_ALL, "cityAlias": matching.CITY_ALIAS,
}
(ROOT / "frontend/src/demo/data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
