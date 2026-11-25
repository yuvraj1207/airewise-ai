import requests

from app.config import Config

# The Gemini model used for recommendations. Change it here if Google retires this one.
GEMINI_MODEL = "gemini-3.5-flash"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

# Gemini can take a few seconds to answer, so allow more time than the weather calls.
TIMEOUT_SECONDS = 30


class GeminiError(Exception):
    """Raised when Gemini cannot give a usable answer."""


def ask_gemini(prompt):
    """Send a text prompt to Gemini and return the text of its reply."""
    api_key = Config.GEMINI_API_KEY
    if not api_key:
        raise GeminiError("The AI assistant is not set up yet (missing API key).")

    url = GEMINI_URL.format(model=GEMINI_MODEL)
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    headers = {"x-goog-api-key": api_key, "Content-Type": "application/json"}

    try:
        response = requests.post(url, json=body, headers=headers, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError) as error:
        # Keep the technical error out of the message the user sees.
        raise GeminiError(
            "The AI recommendations are unavailable right now. Please try again later."
        ) from error

    # Gemini's reply is nested: candidates -> content -> parts -> text.
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError, TypeError) as error:
        raise GeminiError("The AI returned an unexpected answer.") from error