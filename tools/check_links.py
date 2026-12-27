"""Opens every learning link and prints the ones that fail. Run it now and then: python3 tools/check_links.py"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
from app.learning import RESOURCES  # noqa: E402

HEADERS = {"User-Agent": "Mozilla/5.0 (JobPath link check)"}


def check(item):
    key, r = item
    try:
        with httpx.stream("GET", r["url"], headers=HEADERS, follow_redirects=True, timeout=25) as res:
            return key, r["url"], res.status_code
    except httpx.HTTPError as e:
        return key, r["url"], type(e).__name__


with ThreadPoolExecutor(12) as pool:
    results = list(pool.map(check, RESOURCES.items()))
# Some sites refuse scripts with 401, 403 or 429 but open fine in a browser.
unsure = [r for r in results if r[2] in (401, 403, 429)]
broken = [r for r in results if r[2] != 200 and r not in unsure]
for title, rows in (("BROKEN", broken), ("CHECK BY HAND", unsure)):
    for key, url, status in rows:
        print(f"{title:14} {status!s:16} {key:12} {url}")
print(f"{len(results) - len(broken) - len(unsure)} fine, {len(unsure)} to check by hand, {len(broken)} broken")
sys.exit(bool(broken))
