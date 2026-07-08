"""
asana_client.py — creates and manages Asana tasks for proof edit requests.
"""

import json
import urllib.request
import urllib.error

ASANA_API = "https://app.asana.com/api/1.0"


def _headers(pat: str) -> dict:
    return {
        "Authorization":  f"Bearer {pat}",
        "Content-Type":   "application/json",
        "Accept":         "application/json",
    }


def _post(pat: str, path: str, payload: dict) -> dict:
    data = json.dumps({"data": payload}).encode()
    req  = urllib.request.Request(
        ASANA_API + path, data=data, headers=_headers(pat)
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read())["data"]


def _get(pat: str, path: str) -> dict:
    req = urllib.request.Request(ASANA_API + path, headers=_headers(pat))
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read())


def create_task(pat: str, parsed: dict, config) -> dict:
    """Create an Asana task from a parsed email dict. Returns the created task."""

    request_type = parsed.get("request_type", "Other")
    email_name   = parsed.get("email_name", "")
    confidence   = parsed.get("confidence", "low")

    task_name = f"{request_type} — {email_name}" if email_name else request_type

    description = (
        f"**Request type:** {request_type}\n"
        f"**Email / campaign:** {email_name or '—'}\n"
        f"**From:** {parsed.get('am_name', '')} ({parsed.get('am_email', '')})\n\n"
        f"**Edit requested:**\n{parsed.get('edit_description', '')}"
    )

    custom_fields = {}

    if config.ASANA_REQUEST_TYPE_FIELD_GID:
        enum_gid = config.ASANA_REQUEST_TYPE_ENUM_GIDS.get(request_type)
        if enum_gid:
            custom_fields[config.ASANA_REQUEST_TYPE_FIELD_GID] = enum_gid

    if config.ASANA_EMAIL_NAME_FIELD_GID and email_name:
        custom_fields[config.ASANA_EMAIL_NAME_FIELD_GID] = email_name

    if config.ASANA_AM_NAME_FIELD_GID and parsed.get("am_name"):
        custom_fields[config.ASANA_AM_NAME_FIELD_GID] = parsed["am_name"]

    if config.ASANA_AM_EMAIL_FIELD_GID and parsed.get("am_email"):
        custom_fields[config.ASANA_AM_EMAIL_FIELD_GID] = parsed["am_email"]

    if config.ASANA_EDIT_DESC_FIELD_GID and parsed.get("edit_description"):
        custom_fields[config.ASANA_EDIT_DESC_FIELD_GID] = parsed["edit_description"][:1024]

    if config.ASANA_CONFIDENCE_FIELD_GID:
        conf_gid = config.ASANA_CONFIDENCE_ENUM_GIDS.get(confidence)
        if conf_gid:
            custom_fields[config.ASANA_CONFIDENCE_FIELD_GID] = conf_gid

    task = _post(pat, "/tasks", {
        "name":          task_name,
        "notes":         description,
        "projects":      [config.ASANA_PROJECT_GID],
        "custom_fields": custom_fields,
    })

    # Move low-confidence tasks to Flagged section
    if confidence == "low" and config.ASANA_FLAGGED_SECTION_GID:
        _post(pat, f"/sections/{config.ASANA_FLAGGED_SECTION_GID}/addTask",
              {"task": task["gid"]})

    return task


def get_completed_tasks(pat: str, project_gid: str) -> list[dict]:
    """Return tasks completed in the last 30 days."""
    from datetime import datetime, timedelta, timezone
    since = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    resp = _get(pat, f"/projects/{project_gid}/tasks?completed_since={since}&opt_fields=gid,name,completed,custom_fields")
    return [t for t in resp.get("data", []) if t.get("completed")]


def get_task_stories(pat: str, task_gid: str) -> list[dict]:
    """Return all stories (comments/activity) on a task."""
    resp = _get(pat, f"/tasks/{task_gid}/stories?opt_fields=gid,text,type")
    return resp.get("data", [])


def add_comment(pat: str, task_gid: str, text: str):
    """Add a comment to a task."""
    _post(pat, f"/tasks/{task_gid}/stories", {"text": text})
