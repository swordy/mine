"""Email sender via Gmail SMTP (App Password) — veille tech/IA."""

import os
import smtplib
from datetime import date
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
DEFAULT_RECIPIENT = "smeddeb@harington.fr"

MONTHS_FR = {
    1: "janvier", 2: "février", 3: "mars", 4: "avril",
    5: "mai", 6: "juin", 7: "juillet", 8: "août",
    9: "septembre", 10: "octobre", 11: "novembre", 12: "décembre",
}


def _get_recipients() -> list[str]:
    raw = os.environ.get("RECIPIENTS", "").strip()
    if raw:
        return [r.strip() for r in raw.split(",") if r.strip()]
    return [DEFAULT_RECIPIENT]


def send_veille(html_path: str) -> None:
    """Send the veille HTML report as email body via Gmail SMTP."""
    sender = os.environ.get("GMAIL_ADDRESS")
    app_password = os.environ.get("GMAIL_APP_PASSWORD")
    if not sender or not app_password:
        raise RuntimeError("GMAIL_ADDRESS and GMAIL_APP_PASSWORD must be set")

    recipients = _get_recipients()

    today = date.today()
    date_str = f"{today.day} {MONTHS_FR[today.month]} {today.year}"
    subject = f"[Harington] Veille tech/IA — {date_str}"

    msg = MIMEMultipart("alternative")
    msg["From"] = f"Harry Veille <{sender}>"
    msg["To"] = ", ".join(recipients)
    msg["Subject"] = subject

    html_content = Path(html_path).read_text(encoding="utf-8")
    msg.attach(MIMEText(html_content, "html", "utf-8"))

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(sender, app_password)
        server.send_message(msg)

    print(f"[OK] Veille envoyée à {', '.join(recipients)}")


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else f"veille-tech-ia-{date.today()}.html"
    send_veille(path)
