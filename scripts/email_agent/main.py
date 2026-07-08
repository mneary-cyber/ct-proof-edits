"""
main.py — orchestrates the full proof edit request pipeline.

Flow:
  1. Poll Gmail for unread emails
  2. Parse each email with Claude AI
  3. Create an Asana task
  4. Send confirmation email to the AM
  5. Mark the Gmail message as read
"""

import sys
import traceback

from . import config
from .email_poller import fetch_unread, mark_read
from .email_parser import parse_email
from .asana_client import create_task, get_completed_tasks, get_task_stories, add_comment
from .notifier    import send_confirmation, send_completion


def run():
    print("Polling inbox…")
    emails = fetch_unread(config.EMAIL_ADDRESS, config.EMAIL_APP_PASSWORD)
    print(f"  {len(emails)} unread email(s) found")

    SKIP_DOMAINS = {"accounts.google.com", "google.com", "googlemail.com"}

    for em in emails:
        sender_domain = em["sender_email"].split("@")[-1].lower()
        if sender_domain in SKIP_DOMAINS:
            print(f"\nSkipping system email from {em['sender_email']}: {em['subject']!r}")
            mark_read(config.EMAIL_ADDRESS, config.EMAIL_APP_PASSWORD, em["uid"])
            continue

        print(f"\nProcessing: {em['subject']!r} from {em['sender_email']}")
        try:
            parsed = parse_email(em, config.ANTHROPIC_API_KEY)
            print(f"  Parsed → type={parsed.get('request_type')}  "
                  f"email_name={parsed.get('email_name')!r}  "
                  f"confidence={parsed.get('confidence')}")

            task = create_task(config.ASANA_PAT, parsed, config)
            task_url = f"https://app.asana.com/0/{config.ASANA_PROJECT_GID}/{task['gid']}"
            print(f"  Task created: {task_url}")

            if parsed.get("am_email"):
                send_confirmation(
                    email_address = config.EMAIL_ADDRESS,
                    app_password  = config.EMAIL_APP_PASSWORD,
                    to_email      = parsed["am_email"],
                    am_name       = parsed.get("am_name", ""),
                    task_url      = task_url,
                    request_type  = parsed.get("request_type", "Edit Request"),
                    email_name    = parsed.get("email_name", ""),
                )
                print(f"  Confirmation sent to {parsed['am_email']}")

            mark_read(config.EMAIL_ADDRESS, config.EMAIL_APP_PASSWORD, em["uid"])

        except Exception:
            print(f"  ERROR processing email {em['uid']}:")
            traceback.print_exc()
            # Continue to next email rather than crashing the whole run


def check_completions():
    """Send completion emails for tasks marked done in Asana since last 30 days."""
    print("\nChecking for completed tasks…")
    NOTIFIED_MARKER = "COMPLETION_EMAIL_SENT"

    completed = get_completed_tasks(config.ASANA_PAT, config.ASANA_PROJECT_GID)
    print(f"  {len(completed)} completed task(s) found")

    for task in completed:
        task_gid  = task["gid"]
        task_name = task["name"]
        task_url  = f"https://app.asana.com/0/{config.ASANA_PROJECT_GID}/{task_gid}"

        # Check if we've already sent a completion email for this task
        stories = get_task_stories(config.ASANA_PAT, task_gid)
        if any(NOTIFIED_MARKER in (s.get("text") or "") for s in stories):
            continue

        # Extract AM email and name from custom fields
        am_email = ""
        am_name  = ""
        for cf in task.get("custom_fields") or []:
            if cf.get("gid") == config.ASANA_AM_EMAIL_FIELD_GID:
                am_email = cf.get("text_value") or ""
            if cf.get("gid") == config.ASANA_AM_NAME_FIELD_GID:
                am_name = cf.get("text_value") or ""

        if not am_email:
            print(f"  Skipping {task_name!r} — no AM email on task")
            continue

        try:
            send_completion(
                email_address = config.EMAIL_ADDRESS,
                app_password  = config.EMAIL_APP_PASSWORD,
                to_email      = am_email,
                am_name       = am_name,
                task_name     = task_name,
                task_url      = task_url,
            )
            add_comment(config.ASANA_PAT, task_gid, NOTIFIED_MARKER)
            print(f"  Completion email sent to {am_email} for {task_name!r}")
        except Exception:
            print(f"  ERROR sending completion email for {task_name!r}:")
            traceback.print_exc()


if __name__ == "__main__":
    run()
    check_completions()
    sys.exit(0)
