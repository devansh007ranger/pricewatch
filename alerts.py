"""Alert logic and SMTP email sending."""
import os
import smtplib
from email.message import EmailMessage


def should_alert(new_price, previous_price, target):
    """Alert only on a real drop: cheaper than before AND at/below the target.

    With no previous price (first run), alert only if already at/below target.
    """
    if new_price is None or target is None:
        return False
    if new_price > target:
        return False
    return previous_price is None or new_price < previous_price


def send_email(subject, body):
    """Send an email using SMTP settings from environment variables.

    Needs: SMTP_HOST, SMTP_PORT (default 587), SMTP_USER, SMTP_PASSWORD,
    ALERT_TO (defaults to SMTP_USER).
    """
    host = os.environ["SMTP_HOST"]
    port = int(os.environ.get("SMTP_PORT", 587))
    user = os.environ["SMTP_USER"]
    password = os.environ["SMTP_PASSWORD"]
    to_addr = os.environ.get("ALERT_TO", user)

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = to_addr
    msg.set_content(body)

    with smtplib.SMTP(host, port) as server:
        server.starttls()
        server.login(user, password)
        server.send_message(msg)


def send_price_alert(name, url, new_price, previous_price, target):
    old = f"{previous_price:.2f}" if previous_price is not None else "n/a"
    send_email(
        f"Price drop: {name} is now {new_price:.2f}",
        f"{name}\nNow: {new_price:.2f}\nBefore: {old}\nTarget: {target:.2f}\n{url}\n",
    )
