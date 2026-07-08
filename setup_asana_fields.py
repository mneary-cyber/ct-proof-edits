"""
setup_asana_fields.py — one-time script to create all Asana custom fields
for the NA Proof Edit Requests project.

Run once:
  python setup_asana_fields.py

Then copy the printed GIDs into scripts/email_agent/config.py
"""

import json
import os
import urllib.request

# ── Fill these in before running ─────────────────────────────────────────────
ASANA_PAT      = os.environ.get("ASANA_PAT", "YOUR_ASANA_PAT_HERE")
PROJECT_GID    = "1216389498298814"
WORKSPACE_GID  = "8437193015852"
# ─────────────────────────────────────────────────────────────────────────────

BASE    = "https://app.asana.com/api/1.0"
HEADERS = {
    "Authorization": f"Bearer {ASANA_PAT}",
    "Content-Type":  "application/json",
    "Accept":        "application/json",
}


def post(path, payload):
    data = json.dumps({"data": payload}).encode()
    req  = urllib.request.Request(BASE + path, data=data, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read())["data"]


def add_to_project(field_gid):
    post(f"/projects/{PROJECT_GID}/addCustomFieldSetting",
         {"custom_field": field_gid, "is_important": True})


print("Creating custom fields…\n")

# 1. Request Type (enum)
rt = post("/custom_fields", {
    "name": "Request Type", "resource_subtype": "enum", "workspace": WORKSPACE_GID,
    "enum_options": [
        {"name": "Copy / Text Change"},
        {"name": "Image Swap"},
        {"name": "Offer / Deal Change"},
        {"name": "Layout Change"},
        {"name": "Other"},
    ],
})
add_to_project(rt["gid"])
print(f'ASANA_REQUEST_TYPE_FIELD_GID = "{rt["gid"]}"')
print("ASANA_REQUEST_TYPE_ENUM_GIDS = {")
for opt in rt["enum_options"]:
    print(f'    "{opt["name"]}": "{opt["gid"]}",')
print("}\n")

# 2. Email Name (text)
en = post("/custom_fields", {"name": "Email Name", "resource_subtype": "text", "workspace": WORKSPACE_GID})
add_to_project(en["gid"])
print(f'ASANA_EMAIL_NAME_FIELD_GID = "{en["gid"]}"\n')

# 3. AM Name (text)
amn = post("/custom_fields", {"name": "AM Name", "resource_subtype": "text", "workspace": WORKSPACE_GID})
add_to_project(amn["gid"])
print(f'ASANA_AM_NAME_FIELD_GID = "{amn["gid"]}"\n')

# 4. AM Email (text)
ame = post("/custom_fields", {"name": "AM Email", "resource_subtype": "text", "workspace": WORKSPACE_GID})
add_to_project(ame["gid"])
print(f'ASANA_AM_EMAIL_FIELD_GID = "{ame["gid"]}"\n')

# 5. Edit Description (text)
ed = post("/custom_fields", {"name": "Edit Description", "resource_subtype": "text", "workspace": WORKSPACE_GID})
add_to_project(ed["gid"])
print(f'ASANA_EDIT_DESC_FIELD_GID = "{ed["gid"]}"\n')

# 6. Confidence (enum)
conf = post("/custom_fields", {
    "name": "Confidence", "resource_subtype": "enum", "workspace": WORKSPACE_GID,
    "enum_options": [{"name": "high"}, {"name": "low"}],
})
add_to_project(conf["gid"])
print(f'ASANA_CONFIDENCE_FIELD_GID = "{conf["gid"]}"')
print("ASANA_CONFIDENCE_ENUM_GIDS = {")
for opt in conf["enum_options"]:
    print(f'    "{opt["name"]}": "{opt["gid"]}",')
print("}\n")

print("─" * 60)
print("Also add your Flagged section GID:")
print("  GET https://app.asana.com/api/1.0/projects/YOUR_GID/sections")
print("  (Use your Asana PAT as Bearer token)")
print("\nDone! Copy the values above into scripts/email_agent/config.py")
