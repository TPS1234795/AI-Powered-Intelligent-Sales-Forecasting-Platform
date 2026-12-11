import os
from backend.auth import admin,current_user
from fastapi import Header
import secrets
from backend.services.milestone_providers import hubspot_page

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend import models

from backend.schemas_m3 import CRMSyncRequest
from backend.services.crm_service import sync_contacts
from backend.services.hubspot import hubspot_service


router = APIRouter(
    prefix="/api/integrations/crm",
    tags=["Milestone 3 - CRM Integration"]
)


# Generic CRM synchronization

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
        raise HTTPException(status_code=422, detail=str(exc))

    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="CRM sync could not be saved. Check the record identifiers and retry."
        )


@router.post("/{platform}/webhook")
def crm_webhook(
    platform: str,
    payload: CRMSyncRequest,
    x_webhook_key: str = Header(default=""),
    db: Session = Depends(get_db)
):
    key=os.getenv("CRM_WEBHOOK_KEY")
    if not key or not secrets.compare_digest(key,x_webhook_key):
        raise HTTPException(403,"Invalid webhook credentials.")
    return sync_crm(platform, payload, db)


# HubSpot connection status

@router.get("/hubspot/status", dependencies=[Depends(admin)])
def hubspot_status():
    try:
        return hubspot_service.get_status()

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="HubSpot connection failed. Check the configured token."
        )


# Import HubSpot contacts into SalesGenie

@router.post("/hubspot/pull", dependencies=[Depends(admin)])
def pull_hubspot_contacts(
    limit: int = 100,
    db: Session = Depends(get_db)
):
    try:
        return hubspot_service.pull_contacts(db, limit)

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=502,
            detail="HubSpot synchronization failed. Check provider access and try again."
        )


# CRM synchronization logs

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


# CRM contact mappings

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
@router.get("/capabilities")
def capabilities(user=Depends(current_user)):
    return {
        "hubspot_configured": user.role=="admin" and bool(os.getenv("HUBSPOT_ACCESS_TOKEN", "").strip()),
        "transcription_configured": bool(os.getenv("GROQ_API_KEY", "").strip()),
    }


@router.get("/hubspot/contacts", dependencies=[Depends(admin)])
async def preview_contacts(after: str = None, external_id: str = None):
    return await hubspot_page(after, external_id)


@router.get("/mappings")
def contact_mappings(db: Session = Depends(get_db)):
    return db.query(models.CRMContactMapping).order_by(
        models.CRMContactMapping.last_synced_at.desc()
    ).all()
