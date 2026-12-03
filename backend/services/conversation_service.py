
import re
import llm


def summarize_transcript(transcript: str) -> dict:
    """Summarize a sales transcript with LLM and fallback."""

    prompt = f"""
Analyze this sales meeting transcript.
Do not invent facts.

Return JSON with keys:
summary (string),
key_points (array of strings),
action_items (array of objects with task, owner, due_date),
sentiment (positive, neutral, or negative),
outcome (short string).

Transcript:
{transcript[:18000]}
"""

    data, provider = llm.generate_json(
        prompt,
        temperature=0.2
    )

    if data and isinstance(data.get("summary"), str):

        return {
            "summary": data["summary"][:5000],

            "key_points": (
                data.get("key_points")
                if isinstance(data.get("key_points"), list)
                else []
            ),

            "action_items": (
                data.get("action_items")
                if isinstance(data.get("action_items"), list)
                else []
            ),

            "sentiment": data.get("sentiment", "neutral"),

            "outcome": data.get(
                "outcome",
                "Needs follow-up"
            ),

            "source": provider
        }

    # Fallback if AI API is unavailable

    sentences = [
        s.strip()
        for s in re.split(
            r"(?<=[.!?])\s+",
            transcript
        )
        if s.strip()
    ]

    summary = (
        " ".join(sentences[:3])[:1500]
        or transcript[:1500]
    )

    return {
        "summary": summary,
        "key_points": sentences[:5],
        "action_items": [],
        "sentiment": "neutral",
        "outcome": "Review required",
        "source": "extractive-fallback"
    }
