"""Data guard: make sure no tender record is ever lost.

Compares docs/data/tenders.json with an earlier version (a git revision). Every record id
that existed there and is missing now is restored as it was, with a note in its history.
A restored record whose deadline has passed is restored as "closed".

Usage: python scripts/guard_data.py <git-revision>
Prints what was restored. Writes the file only if something was restored.
"""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PATH = "docs/data/tenders.json"
TZ = ZoneInfo("Asia/Jerusalem")


def load_rev(rev: str):
    try:
        out = subprocess.run(["git", "show", f"{rev}:{PATH}"], capture_output=True, text=True, check=True).stdout
        return json.loads(out)
    except (subprocess.CalledProcessError, json.JSONDecodeError):
        return None


def main() -> None:
    rev = sys.argv[1]
    old = load_rev(rev)
    if not old:
        print(f"no earlier version at {rev} – nothing to compare")
        return
    path = Path(PATH)
    new = json.loads(path.read_text(encoding="utf-8"))
    ids = {t["id"] for t in new["tenders"]}
    today = datetime.now(TZ).date().isoformat()

    restored = []
    for t in old["tenders"]:
        if t["id"] in ids:
            continue
        t = dict(t)
        deadline = str(t.get("submission_deadline") or "")[:10]
        if t.get("status") == "open" and deadline and deadline < today:
            t["status"] = "closed"
        t["changes"] = list(t.get("changes") or []) + [{"date": today, "what": "שוחזר אוטומטית – הרשומה נמחקה בעדכון"}]
        new["tenders"].append(t)
        restored.append(t)

    if not restored:
        print(f"ok – all {len(old['tenders'])} earlier records are present ({len(new['tenders'])} now)")
        return
    path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"restored {len(restored)} records:")
    for t in restored:
        print(f"- {t['id']} | {t.get('title')}")


if __name__ == "__main__":
    main()
