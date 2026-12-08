"""Daily status update: move open tenders whose submission deadline has passed to "closed".

Only changes the status of existing records. Never adds or removes records.
A deadline with a date and no time counts as open until the end of that day (Israel time).

Usage: python scripts/close_expired.py [path/to/tenders.json]
Prints the closed tenders; exit code 0 always. Writes the file only if something changed.
"""
import json
import sys
from datetime import datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Jerusalem")


def deadline_end(value: str):
    try:
        if len(value) > 10:
            dt = datetime.fromisoformat(value)
            return dt if dt.tzinfo else dt.replace(tzinfo=TZ)
        return datetime.combine(datetime.fromisoformat(value[:10]).date(), time(23, 59, 59), TZ)
    except ValueError:
        return None


def main() -> None:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/data/tenders.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    now = datetime.now(TZ)
    today = now.date().isoformat()
    before = len(data["tenders"])

    closed = []
    for t in data["tenders"]:
        if t.get("status") != "open" or not t.get("submission_deadline"):
            continue
        end = deadline_end(str(t["submission_deadline"]))
        if end and end < now:
            t["status"] = "closed"
            t["updated_at"] = today
            t.setdefault("changes", []).append({"date": today, "what": "נסגר אוטומטית – מועד ההגשה עבר"})
            closed.append(t)

    assert len(data["tenders"]) == before, "record count changed – refusing to write"
    if closed:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"closed {len(closed)} of {before} records")
    for t in closed:
        print(f"- {t.get('title')} | {t.get('publisher')} | {t.get('submission_deadline')}")


if __name__ == "__main__":
    main()
