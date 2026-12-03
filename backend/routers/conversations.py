from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from database import get_db
import models
from schemas_m3 import ConversationCreate
from services.conversation_service import summarize_transcript
from services.transcription_service import transcribe_audio, transcription_configured
from services.followup_service import generate_followup

router = APIRouter(prefix="/api/conversations", tags=["Milestone 3 - Conversation Intelligence"])


@router.get("/capabilities")
def conversation_capabilities():
    """Capabilities consumed by the existing frontend Meeting Intake screen."""
    return {"transcription_configured": transcription_configured()}


@router.post("/transcribe")
async def transcribe_recording(file: UploadFile = File(...)):
    try:
        content = await file.read()
        return transcribe_audio(file.filename or "recording", content)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    finally:
        await file.close()


@router.post("/summarize", status_code=201)
def create_summary(payload: ConversationCreate, db: Session = Depends(get_db)):
    if db.get(models.Lead, payload.lead_id) is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    try:
        result = summarize_transcript(payload.transcript)
        conversation = models.SalesConversation(
            lead_id=payload.lead_id, title=payload.title, meeting_type=payload.meeting_type,
            transcript=payload.transcript, summary=result["summary"],
            key_points=result["key_points"], action_items=result["action_items"],
            sentiment=result["sentiment"], outcome=result["outcome"], source=result["source"]
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        return conversation
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(exc)}")


@router.get("")
def list_conversations(lead_id: int = None, limit: int = 50, db: Session = Depends(get_db)):
    query = db.query(models.SalesConversation)
    if lead_id is not None:
        query = query.filter(models.SalesConversation.lead_id == lead_id)
    return query.order_by(models.SalesConversation.created_at.desc()).limit(max(1, min(limit, 200))).all()


@router.get("/{conversation_id}/followup")
def conversation_followup(conversation_id: int, db: Session = Depends(get_db)):
    item = db.get(models.SalesConversation, conversation_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return generate_followup(item)


@router.get("/{conversation_id}")
def get_conversation(conversation_id: int, db: Session = Depends(get_db)):
    item = db.get(models.SalesConversation, conversation_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return item
