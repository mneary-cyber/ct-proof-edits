"""
notifier.py — sends confirmation emails via Gmail SMTP.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def send_confirmation(
    email_address: str,
    app_password:  str,
    to_email:      str,
    am_name:       str,
    task_url:      str,
    request_type:  str,
    email_name:    str,
):
    subject = f"Task created: {request_type} — {email_name}" if email_name else f"Task created: {request_type}"

    body = f"""Hi {am_name or 'there'},

Your proof edit request has been received and an Asana task has been created for the content team.

Request type: {request_type}
Email / campaign: {email_name or '—'}

You can track progress here:
{task_url}

You'll receive another email when the edit is complete.

Thanks,
Groupon NA Content Team
"""

    _send(email_address, app_password, to_email, subject, body)


def send_completion(
    email_address: str,
    app_password:  str,
    to_email:      str,
    am_name:       str,
    task_name:     str,
    task_url:      str,
):
    subject = f"Edit complete: {task_name}"

    body = f"""Hi {am_name or 'there'},

Your proof edit request has been completed.

Task: {task_name}
{task_url}

If you need any further changes, just reply to this email or send a new request.

Thanks,
Groupon NA Content Team
"""

    _send(email_address, app_password, to_email, subject, body)


def _clean_password(pw: str) -> str:
    return "".join(c for c in pw if c.isalnum())


def _send(from_addr: str, app_password: str, to_addr: str, subject: str, body: str):
    msg = MIMEMultipart()
    msg["From"]    = from_addr
    msg["To"]      = to_addr
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    import ssl
    context = ssl.create_default_context()
    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.ehlo()
        server.starttls(context=context)
        server.login(from_addr, _clean_password(app_password))
        server.sendmail(from_addr, to_addr, msg.as_string())
