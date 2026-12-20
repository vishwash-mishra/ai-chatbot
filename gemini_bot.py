"""Online mode: talk to Google Gemini through its REST API.

This uses only Python's standard library (urllib), so there is nothing to
install. The API key is read from the GEMINI_API_KEY environment variable.
Never put a key in this file: anything written in code ends up on GitHub.
"""

import json
import os
import urllib.error
import urllib.request

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

# Gemini model ids change over time. Override this without editing the code:
#   export GEMINI_MODEL="gemini-3.5-flash-lite"
DEFAULT_MODEL = "gemini-3.5-flash"

SYSTEM_PROMPT = (
    "You are a friendly, concise assistant inside a small beginner Python project. "
    "Answer in plain language, keep replies short, and say when you are not sure."
)


class GeminiError(Exception):
    """Raised when the Gemini API cannot answer, with a message safe to show the user."""


class GeminiBot:
    """Keeps the conversation history and sends it to Gemini on every turn."""

    def __init__(self, api_key=None, model=None, timeout=45):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY", "").strip()
        if not self.api_key:
            raise GeminiError(
                "No GEMINI_API_KEY found. Get a free key at https://aistudio.google.com/ "
                "then set it, for example: export GEMINI_API_KEY=\"your-key\""
            )
        self.model = model or os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)
        self.timeout = timeout
        # History is a list of {"role": "user"|"model", "parts": [{"text": ...}]}
        self.history = []

    def reset(self):
        """Forget the conversation so far."""
        self.history = []

    def ask(self, message):
        """Send one message and return the reply as plain text."""
        self.history.append({"role": "user", "parts": [{"text": message}]})

        body = {
            "contents": self.history,
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        }
        request = urllib.request.Request(
            API_URL.format(model=self.model),
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                # The header keeps the key out of URLs and logs.
                "x-goog-api-key": self.api_key,
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            # Gemini explains the problem in the response body. Show that, cleaned up.
            detail = _read_error_message(error)
            self.history.pop()  # do not keep a message that was never answered
            raise GeminiError("Gemini returned HTTP {}: {}".format(error.code, detail))
        except urllib.error.URLError as error:
            self.history.pop()
            raise GeminiError("Could not reach Gemini ({}). Check your internet connection.".format(error.reason))
        except TimeoutError:
            self.history.pop()
            raise GeminiError("Gemini took too long to answer. Try again.")

        reply = _read_reply(data)
        if reply is None:
            self.history.pop()
            raise GeminiError("Gemini answered in an unexpected shape: {}".format(str(data)[:200]))

        self.history.append({"role": "model", "parts": [{"text": reply}]})
        return reply


def _read_reply(data):
    """Pull the text out of a Gemini response, or return None if it is not there."""
    try:
        parts = data["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError, TypeError):
        return None
    text = "".join(part.get("text", "") for part in parts).strip()
    return text or None


def _read_error_message(error):
    """Read the human-readable message out of an HTTP error body."""
    try:
        payload = json.loads(error.read().decode("utf-8"))
        message = payload["error"]["message"]
    except Exception:
        return "no details in the response"
    hint = ""
    if "not found" in message.lower() or "not supported" in message.lower():
        hint = " (the model name may have changed - try setting GEMINI_MODEL)"
    elif error.code in (400, 403):
        hint = " (check that the API key is correct and enabled for the Gemini API)"
    elif error.code == 429:
        hint = " (free tier limit reached, wait a moment and try again)"
    return message + hint
