"""
email_poller.py — fetches unread emails via IMAP.
Returns a list of dicts with keys: uid, subject, sender, sender_email, body.
"""

import email
import imaplib
import re

IMAP_SERVER = "imap.gmail.com"


def _clean_password(app_password: str) -> str:
    return "".join(c for c in app_password if c.isalnum())


def fetch_unread(email_address: str, app_password: str) -> list[dict]:
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(email_address, _clean_password(app_password))
    mail.select("inbox")

    _, data = mail.search(None, "UNSEEN")
    uids = data[0].split()

    results = []
    for uid in uids:
        _, msg_data = mail.fetch(uid, "(BODY.PEEK[])")
        raw = msg_data[0][1]
        msg = email.message_from_bytes(raw)

        subject = _decode_header(msg.get("Subject", ""))
        from_raw = msg.get("From", "")
        sender_name, sender_email = _parse_from(from_raw)
        body = _get_body(msg)

        results.append({
            "uid":          uid.decode(),
            "subject":      subject,
            "sender":       sender_name,
            "sender_email": sender_email,
            "body":         body,
        })

    mail.logout()
    return results


def mark_read(email_address: str, app_password: str, uid: str):
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(email_address, _clean_password(app_password))
    mail.select("inbox")
    mail.store(uid, "+FLAGS", "\\Seen")
    mail.logout()


def _decode_header(value: str) -> str:
    parts = email.header.decode_header(value)
    decoded = []
    for part, charset in parts:
        if isinstance(part, bytes):
            decoded.append(part.decode(charset or "utf-8", errors="replace"))
        else:
            decoded.append(part)
    return " ".join(decoded)


def _parse_from(from_raw: str) -> tuple[str, str]:
    m = re.match(r'"?([^"<]+)"?\s*<([^>]+)>', from_raw)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    m = re.match(r"([^@\s]+@[^\s]+)", from_raw)
    if m:
        return m.group(1), m.group(1)
    return from_raw, from_raw


def _get_body(msg) -> str:
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                payload = part.get_payload(decode=True)
                if payload:
                    return payload.decode(part.get_content_charset() or "utf-8", errors="replace")
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            return payload.decode(msg.get_content_charset() or "utf-8", errors="replace")
    return ""
