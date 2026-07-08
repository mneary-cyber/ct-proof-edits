import os

# --- Email inbox ---
EMAIL_ADDRESS    = "grouponnaproofedits@gmail.com"
EMAIL_APP_PASSWORD = os.environ.get("EMAIL_APP_PASSWORD", "")

# --- Anthropic ---
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

# --- Asana ---
ASANA_PAT         = os.environ.get("ASANA_PAT", "")
ASANA_PROJECT_GID = "1216389498298814"

# Custom field GIDs
ASANA_REQUEST_TYPE_FIELD_GID = "1216390028441895"
ASANA_REQUEST_TYPE_ENUM_GIDS = {
    "Copy / Text Change":  "1216390028441896",
    "Image Swap":          "1216390028441897",
    "Offer / Deal Change": "1216390028441898",
    "Layout Change":       "1216390028441899",
    "Other":               "1216390028441900",
}
ASANA_EMAIL_NAME_FIELD_GID   = "1216390067925615"
ASANA_AM_NAME_FIELD_GID      = "1216389906593155"
ASANA_AM_EMAIL_FIELD_GID     = "1216390086315528"
ASANA_EDIT_DESC_FIELD_GID    = "1216390067881209"
ASANA_CONFIDENCE_FIELD_GID   = "1216389907051912"
ASANA_CONFIDENCE_ENUM_GIDS   = {
    "high": "1216389907051913",
    "low":  "1216389907051914",
}

# Section GIDs — add the Flagged section GID once created in Asana
ASANA_FLAGGED_SECTION_GID = ""   # GID of the "Flagged" section
