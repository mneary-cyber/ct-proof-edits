"""
email_parser.py — uses Claude AI to classify a proof edit request email
and extract structured fields.

Returns a dict:
{
    "request_type":   "Copy / Text Change" | "Image Swap" | "Offer / Deal Change" | "Layout Change" | "Other",
    "email_name":     str,   # campaign/email name e.g. "5M_eBay_24/06/26"
    "am_name":        str,
    "am_email":       str,
    "edit_description": str, # plain-English summary of what needs to change
    "confidence":     "high" | "low",
}
"""

import json
import urllib.error
import urllib.request

ANTHROPIC_API = "https://api.anthropic.com/v1/messages"
MODEL         = "claude-haiku-4-5-20251001"

SYSTEM_PROMPT = """You are an assistant that parses emails sent by Account Managers (AMs)
requesting edits to marketing email proofs. Your job is to extract structured information.

Request types (pick the single best fit):
- "Copy / Text Change"  — changing headline, offer text, CTA copy, body text, preheader
- "Image Swap"          — replacing a hero image, logo, banner, or other image
- "Offer / Deal Change" — swapping an offer, changing a URL, promo code, or deal details
- "Layout Change"       — moving, adding, or removing sections or blocks
- "Other"               — anything that doesn't fit above

Confidence:
- "high" — the email clearly describes a specific edit to a named email/campaign
- "low"  — the request is vague, missing key info, or you are unsure what they want

Always respond with valid JSON only. No explanation, no markdown.
"""

USER_TEMPLATE = """Parse this email and return a JSON object with these exact keys:
request_type, email_name, am_name, am_email, edit_description, confidence.

For edit_description: write a short plain-English summary of what the AM wants changed (1-3 sentences max).
For email_name: extract the campaign or email name as written by the AM. If not present, use "".
For am_name / am_email: use the sender name and email from the header — they are provided below.

Sender name:  {sender_name}
Sender email: {sender_email}
Subject:      {subject}

Email body:
{body}
"""


def parse_email(email_dict: dict, anthropic_api_key: str) -> dict:
    prompt = USER_TEMPLATE.format(
        sender_name=email_dict.get("sender", ""),
        sender_email=email_dict.get("sender_email", ""),
        subject=email_dict.get("subject", ""),
        body=email_dict.get("body", ""),
    )

    payload = json.dumps({
        "model": MODEL,
        "max_tokens": 512,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": prompt}],
    }).encode()

    req = urllib.request.Request(
        ANTHROPIC_API,
        data=payload,
        headers={
            "x-api-key":         anthropic_api_key,
            "anthropic-version": "2023-06-01",
            "content-type":      "application/json",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            resp = json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Anthropic API error {e.code}: {body}") from e

    text = resp["content"][0]["text"].strip()
    # Strip markdown code fences if present
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())
