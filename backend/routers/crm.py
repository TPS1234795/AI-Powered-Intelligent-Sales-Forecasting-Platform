
import os
from fastapi import APIRouter, Depends, HTTPException
from services.milestone_providers import hubspot_page
from sqlalchemy.orm import Session

from database import get_db
import models
from schemas_m3 import CRMSyncRequest
from services.crm_service import sync_contacts

router = APIRouter(
    prefix="/api/integrations/crm",
    tags=["Milestone 3 - CRM Integration"]
)


@router.post("/{platform}/sync")
def sync_crm(
    platform: str,
    payload: CRMSyncRequest,
    db: Session = Depends(get_db)
):
    try:
        return sync_contacts(
            db,
            platform.lower(),
            payload.records
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"CRM sync failed: {str(exc)}"
        )


@router.post("/{platform}/webhook")
def crm_webhook(
    platform: str,
    payload: CRMSyncRequest,
    db: Session = Depends(get_db)
):
    """Generic inbound CRM webhook."""
    return sync_crm(platform, payload, db)


@router.get("/logs")
def crm_sync_logs(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    limit = max(1, min(limit, 200))

    return db.query(
        models.CRMSyncLog
    ).order_by(
        models.CRMSyncLog.created_at.desc()
    ).limit(limit).all()


@router.get("/capabilities")
def capabilities():
    return {
        "hubspot_configured": bool(os.getenv("HUBSPOT_ACCESS_TOKEN", "").strip()),
        "transcription_configured": bool(os.getenv("GROQ_API_KEY", "").strip()),
    }


@router.get("/hubspot/contacts")
async def preview_contacts(after: str = None, external_id: str = None):
    return await hubspot_page(after, external_id)


@router.get("/mappings")
def contact_mappings(db: Session = Depends(get_db)):
    return db.query(models.CRMContactMapping).order_by(
        models.CRMContactMapping.last_synced_at.desc()
    ).all()


@router.get("/mappings/{lead_id}")
def lead_crm_mappings(
    lead_id: int,
    db: Session = Depends(get_db)
):
    if db.get(models.Lead, lead_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    return db.query(
        models.CRMContactMapping
    ).filter_by(
        lead_id=lead_id
    ).all()
