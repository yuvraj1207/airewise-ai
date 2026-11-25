from unittest.mock import Mock, patch

import pytest
import requests

from app.services.gemini_service import GeminiError, ask_gemini

REQUESTS_POST = "app.services.gemini_service.requests.post"
FAKE_KEY = "app.services.gemini_service.Config.GEMINI_API_KEY"


def make_mock_response(json_data):
    """Build a fake HTTP response that returns json_data."""
    response = Mock()
    response.json.return_value = json_data
    response.raise_for_status.return_value = None
    return response


def test_returns_the_reply_text():
    fake = {"candidates": [{"content": {"parts": [{"text": "  Stay indoors today.  "}]}}]}
    with patch(FAKE_KEY, "test-key"), patch(REQUESTS_POST, return_value=make_mock_response(fake)):
        assert ask_gemini("How is the air?") == "Stay indoors today."


def test_missing_key_raises_before_any_call():
    with patch(FAKE_KEY, None), patch(REQUESTS_POST) as fake_post:
        with pytest.raises(GeminiError, match="not set up yet"):
            ask_gemini("How is the air?")
    fake_post.assert_not_called()


def test_network_error_gives_friendly_message():
    with patch(FAKE_KEY, "test-key"), \
         patch(REQUESTS_POST, side_effect=requests.ConnectionError("no internet")):
        with pytest.raises(GeminiError, match="unavailable right now"):
            ask_gemini("How is the air?")


def test_unexpected_answer_raises_error():
    with patch(FAKE_KEY, "test-key"), patch(REQUESTS_POST, return_value=make_mock_response({})):
        with pytest.raises(GeminiError, match="unexpected answer"):
            ask_gemini("How is the air?")