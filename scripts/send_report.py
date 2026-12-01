"""Send a weekly report (Markdown) as an RTL HTML email over SMTP.

Usage: python scripts/send_report.py reports/2026-12-06.md

Environment:
  MAIL_USERNAME  SMTP login (e.g. you@gmail.com)
  MAIL_PASSWORD  SMTP password (for Gmail: an App Password)
  MAIL_TO        recipient(s), comma separated (default: MAIL_USERNAME)
  SMTP_SERVER    default smtp.gmail.com
  SMTP_PORT      default 465 (SSL)
"""
import os
import smtplib
import sys
from email.message import EmailMessage
from pathlib import Path

import markdown

STYLE = """
body { margin:0; padding:0; background:#f6f5f1; }
.wrap { max-width:720px; margin:0 auto; padding:24px 20px; background:#ffffff;
        font-family: Arial, 'Segoe UI', sans-serif; font-size:15px; line-height:1.6; color:#1c1b19; }
h1 { font-size:22px; margin:0 0 8px; }
h2 { font-size:17px; margin:28px 0 8px; padding-bottom:4px; border-bottom:1px solid #e4e1d8; }
a { color:#1f4fd1; }
ul { padding-right:20px; padding-left:0; margin:6px 0; }
li { margin:6px 0; }
table { border-collapse:collapse; width:100%; font-size:14px; margin:8px 0; }
th, td { border:1px solid #e4e1d8; padding:6px 8px; text-align:right; }
th { background:#fbfaf7; }
hr { border:none; border-top:1px solid #e4e1d8; margin:24px 0 12px; }
p { margin:6px 0; }
"""


def main() -> None:
    report = Path(sys.argv[1])
    md_text = report.read_text(encoding="utf-8")
    title = next((l.lstrip("# ").strip() for l in md_text.splitlines() if l.startswith("# ")), report.stem)
    body = markdown.markdown(md_text, extensions=["tables", "sane_lists"])
    html = (
        f'<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8"><style>{STYLE}</style></head>'
        f'<body dir="rtl"><div class="wrap" dir="rtl">{body}</div></body></html>'
    )

    user = os.environ["MAIL_USERNAME"]
    to = os.environ.get("MAIL_TO") or user
    msg = EmailMessage()
    msg["Subject"] = title
    msg["From"] = f"סוכן המכרזים <{user}>"
    msg["To"] = to
    msg.set_content(md_text)
    msg.add_alternative(html, subtype="html")

    server = os.environ.get("SMTP_SERVER") or "smtp.gmail.com"
    port = int(os.environ.get("SMTP_PORT") or 465)
    with smtplib.SMTP_SSL(server, port) as s:
        s.login(user, os.environ["MAIL_PASSWORD"])
        s.send_message(msg)
    print(f"sent '{title}' to {to}")


if __name__ == "__main__":
    main()
