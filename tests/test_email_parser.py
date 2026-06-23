"""Tests for email_parser output shape (no live API calls)."""

import json
import sys
import types
import unittest
from unittest.mock import MagicMock, patch


# Minimal stub so we can import email_parser without real dependencies
def _make_mock_response(payload: dict):
    raw = json.dumps({"content": [{"text": json.dumps(payload)}]}).encode()
    mock_resp = MagicMock()
    mock_resp.read.return_value = raw
    mock_resp.__enter__ = lambda s: s
    mock_resp.__exit__ = MagicMock(return_value=False)
    return mock_resp


VALID_PARSE = {
    "request_type":     "Copy / Text Change",
    "email_name":       "5M_eBay_24/06/26",
    "am_name":          "Jane Smith",
    "am_email":         "jane@groupon.com",
    "edit_description": "Change the hero headline to 'Save big on eBay'.",
    "confidence":       "high",
}


class TestEmailParserShape(unittest.TestCase):

    def _parse(self, payload):
        from scripts.email_agent.email_parser import parse_email
        email_dict = {
            "subject":      "Proof edit — 5M_eBay_24/06/26",
            "sender":       "Jane Smith",
            "sender_email": "jane@groupon.com",
            "body":         "Hi, please change the hero headline to 'Save big on eBay'. Thanks.",
        }
        with patch("urllib.request.urlopen", return_value=_make_mock_response(payload)):
            return parse_email(email_dict, "fake-key")

    def test_required_keys_present(self):
        result = self._parse(VALID_PARSE)
        for key in ("request_type", "email_name", "am_name", "am_email",
                    "edit_description", "confidence"):
            self.assertIn(key, result)

    def test_request_type_valid(self):
        result = self._parse(VALID_PARSE)
        valid = {"Copy / Text Change", "Image Swap", "Offer / Deal Change",
                 "Layout Change", "Other"}
        self.assertIn(result["request_type"], valid)

    def test_confidence_valid(self):
        result = self._parse(VALID_PARSE)
        self.assertIn(result["confidence"], {"high", "low"})

    def test_low_confidence_parsed(self):
        payload = dict(VALID_PARSE, confidence="low", edit_description="")
        result  = self._parse(payload)
        self.assertEqual(result["confidence"], "low")


class TestEmailParserRequestTypes(unittest.TestCase):

    def _parse_type(self, request_type):
        from scripts.email_agent.email_parser import parse_email
        payload = dict(VALID_PARSE, request_type=request_type)
        email_dict = {"subject": "", "sender": "", "sender_email": "", "body": ""}
        with patch("urllib.request.urlopen", return_value=_make_mock_response(payload)):
            return parse_email(email_dict, "fake-key")

    def test_copy_text_change(self):
        self.assertEqual(self._parse_type("Copy / Text Change")["request_type"], "Copy / Text Change")

    def test_image_swap(self):
        self.assertEqual(self._parse_type("Image Swap")["request_type"], "Image Swap")

    def test_offer_deal_change(self):
        self.assertEqual(self._parse_type("Offer / Deal Change")["request_type"], "Offer / Deal Change")

    def test_layout_change(self):
        self.assertEqual(self._parse_type("Layout Change")["request_type"], "Layout Change")

    def test_other(self):
        self.assertEqual(self._parse_type("Other")["request_type"], "Other")


if __name__ == "__main__":
    unittest.main()
