import os

# --- Email inbox ---
EMAIL_ADDRESS    = "your-inbox@gmail.com"   # Gmail address the agent polls
EMAIL_APP_PASSWORD = os.environ.get("EMAIL_APP_PASSWORD", "")

# --- Anthropic ---
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

# --- Asana ---
ASANA_PAT         = os.environ.get("ASANA_PAT", "")
ASANA_PROJECT_GID = "YOUR_PROJECT_GID"

# Custom field GIDs — populate by running setup_asana_fields.py
ASANA_REQUEST_TYPE_FIELD_GID = ""
ASANA_REQUEST_TYPE_ENUM_GIDS = {
    "Copy / Text Change":  "",
    "Image Swap":          "",
    "Offer / Deal Change": "",
    "Layout Change":       "",
    "Other":               "",
}
ASANA_EMAIL_NAME_FIELD_GID   = ""
ASANA_AM_NAME_FIELD_GID      = ""
ASANA_AM_EMAIL_FIELD_GID     = ""
ASANA_EDIT_DESC_FIELD_GID    = ""
ASANA_CONFIDENCE_FIELD_GID   = ""
ASANA_CONFIDENCE_ENUM_GIDS   = {
    "high": "",
    "low":  "",
}

# Section GIDs — populate after running setup_asana_fields.py
ASANA_FLAGGED_SECTION_GID = ""   # GID of the "Flagged" section
