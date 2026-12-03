
import re
import llm


def summarize_transcript(transcript: str) -> dict:
    """Generate a sales meeting summary using Gemini/OpenAI."""

    transcript = (transcript or "").strip()

    if not transcript:
        return {
            "summary": "No transcript provided.",
            "key_points": [],
            "action_items": [],
            "sentiment": "neutral",
            "outcome": "Review required",
            "source": "extractive-fallback"
        }

    prompt = f"""
You are an expert sales meeting analyst.

Analyze the following sales meeting transcript.
Use ONLY facts present in the transcript. Do not invent information.

Return one valid JSON object with exactly these keys:

{{
    "summary": "A concise meeting summary",
    "key_points": ["Important point 1", "Important point 2"],
    "action_items": [
        {{
            "task": "Action to perform",
            "owner": "Responsible person or Unassigned",
            "due_date": "Due date or Not specified"
        }}
    ],
    "sentiment": "positive, neutral, or negative",
    "outcome": "Short meeting outcome"
}}

Transcript:
{transcript[:18000]}
"""

    try:
        data, provider_name = llm.generate_json(
            prompt,
            temperature=0.2
        )

        print("Conversation AI provider:", provider_name)
        print("Conversation AI response:", data)

        if isinstance(data, dict):

            summary = data.get("summary")

            if isinstance(summary, str) and summary.strip():

                key_points = data.get("key_points", [])

                if not isinstance(key_points, list):
                    key_points = []

                action_items = data.get("action_items", [])

                if not isinstance(action_items, list):
                    action_items = []

                # Normalize action item fields.
                normalized_actions = []

                for item in action_items:
                    if isinstance(item, dict):
                        normalized_actions.append({
                            "task": item.get("task", "Not specified"),
                            "owner": item.get(
                                "owner",
                                item.get("assignee", "Unassigned")
                            ),
                            "due_date": item.get(
                                "due_date",
                                item.get("deadline", "Not specified")
                            )
                        })

                sentiment = str(
                    data.get("sentiment", "neutral")
                ).lower()

                if sentiment not in (
                    "positive", "neutral", "negative"
                ):
                    sentiment = "neutral"

                return {
                    "summary": summary.strip()[:5000],
                    "key_points": [
                        str(point) for point in key_points[:10]
                    ],
                    "action_items": normalized_actions[:20],
                    "sentiment": sentiment,
                    "outcome": str(
                        data.get("outcome", "Needs follow-up")
                    )[:500],
                    "source": (
                        provider_name
                        if provider_name in ("gemini", "openai")
                        else "ai"
                    )
                }

        print("AI did not return a valid summary. Using fallback.")

    except Exception as error:
        print(
            "Conversation summarization error:",
            type(error).__name__,
            str(error)
        )

    # Rule-based fallback
    sentences = [
        sentence.strip()
        for sentence in re.split(
            r"(?<=[.!?])\s+",
            transcript
        )
        if sentence.strip()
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
