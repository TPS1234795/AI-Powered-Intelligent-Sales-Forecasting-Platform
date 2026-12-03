
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from services.milestone_providers import transcribe
from sqlalchemy.orm import Session

from database import get_db
import models
from schemas_m3 import ConversationCreate
from services.conversation_service import summarize_transcript

router = APIRouter(
    prefix="/api/conversations",
    tags=["Milestone 3 - Conversation Intelligence"]
)


@router.post("/transcribe")
async def transcribe_recording(file: UploadFile = File(...)):
    return await transcribe(file)


@router.post("/summarize", status_code=201)
def create_summary(
    payload: ConversationCreate,
    db: Session = Depends(get_db)
):
    lead = db.get(models.Lead, payload.lead_id)

    if lead is None:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    try:
        result = summarize_transcript(payload.transcript)

        conversation = models.SalesConversation(
            lead_id=payload.lead_id,
            title=payload.title,
            meeting_type=payload.meeting_type,
            transcript=payload.transcript,
            summary=result["summary"],
            key_points=result["key_points"],
            action_items=result["action_items"],
            sentiment=result["sentiment"],
            outcome=result["outcome"],
            source=result["source"]
        )

        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        return conversation

    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Summarization failed: {str(exc)}"
        )


@router.get("")
def list_conversations(
    lead_id: int = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    query = db.query(models.SalesConversation)

    if lead_id is not None:
        query = query.filter(
            models.SalesConversation.lead_id == lead_id
        )

    return query.order_by(
        models.SalesConversation.created_at.desc()
    ).limit(max(1, min(limit, 200))).all()


@router.get("/{conversation_id}")
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    item = db.get(
        models.SalesConversation,
        conversation_id
    )

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return item


@router.post("/{conversation_id}/draft", status_code=201)
def draft_follow_up(conversation_id: int, db: Session = Depends(get_db)):
    meeting = get_conversation(conversation_id, db)
    lead = db.get(models.Lead, meeting.lead_id)
    if lead is None:
        raise HTTPException(404, "The linked lead is no longer available.")
    tasks = [item.get("task") if isinstance(item, dict) else item
             for item in (meeting.action_items or [])]
    next_steps = "\n".join(f"- {task}" for task in tasks if isinstance(task, str) and task.strip())
    name = (lead.contact_name or "").split()
    body = f"Hi {name[0] if name else 'there'},\n\nThanks for taking the time to meet.\n\n{meeting.summary or ''}"
    if next_steps:
        body += f"\n\nNext steps we discussed:\n{next_steps}"
    body += "\n\nPlease let me know if I missed anything."
    draft = models.OutreachCampaign(
        lead_id=lead.lead_id, channel="email", campaign_status="Draft",
        email_subject=f"Follow-up on {meeting.title or 'our meeting'}"[:300],
        email_content=body, goal="follow_up", source="meeting", tone="professional",
    )
    db.add(draft)
    db.commit()
    db.refresh(draft)
    return draft
