"""Unit tests for bilingual, choice-based messaging."""

from core import messages


def test_english_message_contains_name_and_choice():
    msg = messages.build_message("adult", "high", "en", "Asha", "Reason here.")
    assert "Asha" in msg
    assert "Would you like" in msg


def test_hindi_message_renders_devanagari():
    msg = messages.build_message("adult", "high", "hi", "Asha", "कारण।")
    assert "नमस्ते" in msg
    assert "क्या आप" in msg


def test_caregiver_audience_used_for_children():
    msg = messages.build_message("caregiver", "moderate", "en", "Aarav", "")
    assert "family" in msg


def test_unknown_language_falls_back_to_english():
    msg = messages.build_message("adult", "low", "xx", "Asha", "")
    assert "Namaste" in msg


def test_reason_snippets_join():
    text = messages.reasons_for(["low_dds", "overdue"], "en")
    assert "few food groups" in text.lower()
    assert "overdue" in text.lower()
