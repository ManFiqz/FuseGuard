"""
Lightweight email notifications.

Uses stdlib smtplib only — no new dependency. All SMTP settings come from
environment variables that the operator sets themselves (in backend/.env);
this module never receives or stores literal credentials beyond what's
already configured there. If SMTP isn't configured, every function here is
a no-op (logged, not raised) so the rest of the app keeps working.

Required env vars to enable sending:
    SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_FROM
Optional:
    SMTP_USE_TLS (default "true")
"""

import logging
import os
import smtplib
from email.message import EmailMessage

logger = logging.getLogger(__name__)


def _smtp_configured():
    return bool(os.environ.get("SMTP_HOST") and os.environ.get("SMTP_FROM"))


def send_email(to_address, subject, body):
    if not to_address:
        return False
    if not _smtp_configured():
        logger.info("SMTP not configured — skipping email %r to %s", subject, to_address)
        return False

    host = os.environ.get("SMTP_HOST")
    port = int(os.environ.get("SMTP_PORT", 587))
    user = os.environ.get("SMTP_USER", "")
    password = os.environ.get("SMTP_PASSWORD", "")
    sender = os.environ.get("SMTP_FROM")
    use_tls = os.environ.get("SMTP_USE_TLS", "true").lower() != "false"

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = to_address
    msg.set_content(body)

    try:
        with smtplib.SMTP(host, port, timeout=10) as server:
            if use_tls:
                server.starttls()
            if user:
                server.login(user, password)
            server.send_message(msg)
        logger.info("Sent email %r to %s", subject, to_address)
        return True
    except Exception as exc:
        logger.error("Failed to send email to %s: %s", to_address, exc)
        return False


def notify_report_rejected(report):
    """Email the technician who submitted a report when a manager rejects it."""
    submitter = report.submitter
    if not submitter or not submitter.email:
        return False

    subject = f"FuseGuard: Incident report for {f'AL-{report.alert_id:04d}'} was rejected"
    body = (
        f"Hi {submitter.name},\n\n"
        f"Your incident report for alert AL-{report.alert_id:04d} "
        f"(Room {report.room_id}{', breaker ' + report.breaker_label if report.breaker_label else ''}) "
        "was reviewed and rejected.\n\n"
        f"Reviewer notes:\n{report.review_notes or '(no notes provided)'}\n\n"
        "Please review the feedback and resubmit if needed.\n\n"
        "— FuseGuard"
    )
    return send_email(submitter.email, subject, body)


def notify_managers_unacknowledged_critical(alert, managers, elapsed_minutes):
    """Email all managers when a critical alert has gone unacknowledged too long."""
    subject = f"FuseGuard: Critical alert {alert.to_dict()['id']} unacknowledged for {int(elapsed_minutes)}m"
    body = (
        f"A critical alert in Room {alert.room_id} has been open and unacknowledged "
        f"for {int(elapsed_minutes)} minutes.\n\n"
        f"Title: {alert.title}\n"
        f"Summary: {alert.summary or '—'}\n\n"
        "Please check the dashboard and acknowledge or assign this immediately.\n\n"
        "— FuseGuard"
    )
    sent_any = False
    for m in managers:
        if m.email and send_email(m.email, subject, body):
            sent_any = True
    return sent_any
