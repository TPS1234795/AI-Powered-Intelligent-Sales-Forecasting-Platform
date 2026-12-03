
"""
Shared LLM helper (Gemini or OpenAI).

Always returns None on failure so callers can fall back
to rule-based logic or email templates.
"""

import json
import os
import re
from typing import Optional, Tuple

import httpx


# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

def _timeout() -> float:
    """Get API request timeout from environment variables."""

    try:
        return float(
            os.getenv("LLM_TIMEOUT_SECONDS", "15")
        )

    except ValueError:
        return 15.0


# ---------------------------------------------------------
# SELECT AI PROVIDER
# ---------------------------------------------------------

def provider() -> str:
    """
    Return the configured AI provider.

    Supported providers:
    - Gemini
    - OpenAI
    - None (rule-based fallback)
    """

    choice = os.getenv(
        "LLM_PROVIDER",
        ""
    ).strip().lower()

    has_gemini = bool(
        os.getenv("GEMINI_API_KEY")
    )

    has_openai = bool(
        os.getenv("OPENAI_API_KEY")
    )

    # Disable AI when rules-only mode is selected.
    if choice in ("none", "off", "rules"):
        return "none"

    # Use Gemini if configured.
    if choice == "gemini":

        return (
            "gemini"
            if has_gemini
            else "none"
        )

    # Use OpenAI if configured.
    if choice == "openai":

        return (
            "openai"
            if has_openai
            else "none"
        )

    # Automatically select an available provider.
    return (
        "gemini"
        if has_gemini
        else "openai"
        if has_openai
        else "none"
    )


# ---------------------------------------------------------
# PARSE JSON RESPONSE
# ---------------------------------------------------------

def _parse_json(text: str) -> Optional[dict]:
    """
    Convert AI-generated text into a Python dictionary.

    Handles normal JSON and JSON wrapped in Markdown fences.
    """

    text = (text or "").strip()

    # Remove Markdown code fences.
    text = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        text
    )

    try:

        data = json.loads(text)

    except json.JSONDecodeError:

        # Try extracting a JSON object from the response.
        match = re.search(
            r"\{.*\}",
            text,
            re.S
        )

        if not match:
            return None

        try:

            data = json.loads(
                match.group(0)
            )

        except json.JSONDecodeError:

            return None

    return (
        data
        if isinstance(data, dict)
        else None
    )


# ---------------------------------------------------------
# GENERATE JSON USING GEMINI OR OPENAI
# ---------------------------------------------------------

def generate_json(
    prompt: str,
    temperature: float = 0.4
) -> Tuple[Optional[dict], str]:

    """
    Ask the configured AI provider to generate JSON.

    Returns:
        (response_dictionary, provider_name)

    If an API request fails, returns:
        (None, provider_name)
    """

    name = provider()

    try:

        # -------------------------------------------------
        # GEMINI API
        # -------------------------------------------------

        if name == "gemini":

            model = os.getenv(
                "GEMINI_MODEL",
                "gemini-2.5-flash"
            )

            response = httpx.post(

                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",

                params={
                    "key": os.getenv("GEMINI_API_KEY")
                },

                timeout=_timeout(),

                json={
                    "contents": [
                        {
                            "parts": [
                                {
                                    "text": prompt
                                }
                            ]
                        }
                    ],

                    "generationConfig": {
                        "responseMimeType": "application/json",
                        "temperature": temperature
                    }
                }
            )

            # Raise an exception for unsuccessful HTTP responses.
            response.raise_for_status()

            result = response.json()

            generated_text = (
                result["candidates"][0]
                ["content"]["parts"][0]["text"]
            )

            return (
                _parse_json(generated_text),
                name
            )

        # -------------------------------------------------
        # OPENAI API
        # -------------------------------------------------

        if name == "openai":

            response = httpx.post(

                "https://api.openai.com/v1/chat/completions",

                headers={
                    "Authorization": (
                        f"Bearer {os.getenv('OPENAI_API_KEY')}"
                    )
                },

                timeout=_timeout(),

                json={

                    "model": os.getenv(
                        "OPENAI_MODEL",
                        "gpt-4o-mini"
                    ),

                    "temperature": temperature,

                    "response_format": {
                        "type": "json_object"
                    },

                    "messages": [

                        {
                            "role": "system",
                            "content": (
                                "Reply with a single JSON object only."
                            )
                        },

                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                }
            )

            response.raise_for_status()

            result = response.json()

            generated_text = (
                result["choices"][0]
                ["message"]["content"]
            )

            return (
                _parse_json(generated_text),
                name
            )

    except Exception:

        # Do not crash the application if AI is unavailable.
        return None, name

    return None, "none"
