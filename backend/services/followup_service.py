
from datetime import datetime, timezone

import llm
from sqlalchemy.orm import Session, joinedload

from models import Lead


def normalize_datetime(value):
    """Convert datetime values to timezone-naive UTC."""

    if value is None:
        return None

    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)

    return value


def generate_followup(conversation) -> dict:
    """Generate evidence-based next-step recommendations and follow-up drafts."""

    prompt = f'''You are a careful B2B sales assistant. Use ONLY the meeting information below.
Do not invent customer commitments, prices, dates, owners, or product capabilities.
Return JSON only with keys: next_action, rationale, urgency (low|medium|high),
followup_subject, followup_email, followup_message.
Make the email personalized, concise, professional, and grounded in the transcript.
If no concrete next step is agreed, recommend a human review rather than inventing one.
Meeting title: {conversation.title or 'Sales meeting'}
Meeting type: {conversation.meeting_type or 'Meeting'}
Summary: {conversation.summary or ''}
Key points: {conversation.key_points or []}
Action items: {conversation.action_items or []}
Transcript: {(conversation.transcript or '')[:12000]}'''

    try:
        data, provider = llm.generate_json(prompt, temperature=0.3)

        if isinstance(data, dict) and data.get("next_action") and data.get("followup_email"):
            urgency = str(data.get("urgency", "medium")).lower()

            if urgency not in {"low", "medium", "high"}:
                urgency = "medium"

            return {
                "conversation_id": conversation.conversation_id,
                "next_action": str(data["next_action"])[:500],
                "rationale": str(data.get("rationale", ""))[:1000],
                "urgency": urgency,
                "followup_subject": str(
                    data.get(
                        "followup_subject",
                        "Following up on our conversation"
                    )
                )[:250],
                "followup_email": str(data["followup_email"])[:5000],
                "followup_message": str(
                    data.get("followup_message", "")
                )[:1500],
                "source": provider,
            }

    except Exception as exc:
        print(f"Follow-up AI error: {type(exc).__name__}: {exc}")

    return {
        "conversation_id": conversation.conversation_id,
        "next_action": "Review the meeting notes and confirm the next step with the lead.",
        "rationale": "AI generation was unavailable; no unsupported commitment has been assumed.",
        "urgency": "medium",
        "followup_subject": "Thank you for your time",
        "followup_email": (
            "Hello,\n\n"
            "Thank you for taking the time to speak with us. "
            "We will review the points discussed and follow up once "
            "the next steps are confirmed.\n\nBest regards"
        ),
        "followup_message": (
            "Thank you for the discussion. We will review the points "
            "covered and confirm the next steps."
        ),
        "source": "template-fallback",
    }


def get_followup_recommendations(db: Session):
    """
    Generate automated follow-up recommendations
    using existing lead and engagement information.
    """

    leads = (
        db.query(Lead)
        .options(
            joinedload(Lead.scores),
            joinedload(Lead.events),
            joinedload(Lead.campaigns)
        )
        .filter(
            ~Lead.lead_status.in_(["Closed Won", "Closed Lost"])
        )
        .all()
    )

    recommendations = []
    now = datetime.utcnow()

    for lead in leads:
        latest_score = lead.scores[0] if lead.scores else None

        events = sorted(
            lead.events,
            key=lambda event: (
                normalize_datetime(event.occurred_at) or datetime.min
            ),
            reverse=True
        )

        latest_event = events[0] if events else None

        last_activity = (
            normalize_datetime(latest_event.occurred_at)
            if latest_event
            else normalize_datetime(lead.updated_at or lead.created_at)
        )

        days_inactive = (
            (now - last_activity).days
            if last_activity
            else 0
        )

        event_type = (
            latest_event.event_type.lower()
            if latest_event
            else "none"
        )

        if event_type == "replied":
            action = "Review reply and schedule next conversation"
            timing = "Within 24 hours"
            reason = "Lead has replied"

        elif event_type == "clicked":
            action = "Send a personalized follow-up email"
            timing = "Within 24 hours"
            reason = "Lead showed interest by clicking"

        elif event_type == "opened":
            action = "Send a follow-up with additional information"
            timing = "Within 48 hours"
            reason = "Lead opened the outreach email"

        elif event_type == "bounced":
            action = "Verify and update contact email"
            timing = "After contact details are corrected"
            reason = "Previous email bounced"

        elif days_inactive >= 7:
            action = "Send a re-engagement email"
            timing = "Today"
            reason = f"No activity for {days_inactive} days"

        elif lead.lead_status == "Proposal":
            action = "Follow up on the submitted proposal"
            timing = "Within 2 days"
            reason = "Proposal stage requires follow-up"

        elif lead.lead_status == "Negotiation":
            action = "Schedule a negotiation discussion"
            timing = "Within 24 hours"
            reason = "Lead is in negotiation"

        else:
            action = "Continue personalized outreach"
            timing = "Within 3 days"
            reason = "Regular lead engagement required"

        priority = (
            latest_score.priority_level
            if latest_score
            else "Medium"
        )

        recommendations.append({
            "lead_id": lead.lead_id,
            "company_name": lead.company_name,
            "contact_name": lead.contact_name,
            "lead_status": lead.lead_status,
            "lead_score": (
                latest_score.lead_score
                if latest_score else None
            ),
            "priority": priority,
            "last_activity": (
                last_activity.isoformat()
                if last_activity else None
            ),
            "days_inactive": days_inactive,
            "last_event": event_type,
            "recommended_action": action,
            "recommended_timing": timing,
            "reason": reason
        })

    priority_order = {
        "High": 0,
        "Medium": 1,
        "Low": 2
    }

    recommendations.sort(
        key=lambda item: (
            priority_order.get(item["priority"], 3),
            -item["days_inactive"]
        )
    )

    return {
        "total_recommendations": len(recommendations),
        "generated_at": now.isoformat(),
        "recommendations": recommendations
    }
