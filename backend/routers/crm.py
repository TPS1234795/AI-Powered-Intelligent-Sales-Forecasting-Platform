
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
import models

from schemas_m3 import CRMSyncRequest
from services.crm_service import sync_contacts
from services.hubspot import hubspot_service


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
            detail=f"CRM sync failed: {str(exc)}"
        )


@router.post("/{platform}/webhook")
def crm_webhook(
    platform: str,
    payload: CRMSyncRequest,
    db: Session = Depends(get_db)
):
    return sync_crm(platform, payload, db)


# HubSpot connection status

@router.get("/hubspot/status")
def hubspot_status():
    try:
        return hubspot_service.get_status()

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"HubSpot connection error: {str(exc)}"
        )


# Import HubSpot contacts into SalesGenie

@router.post("/hubspot/pull")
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
            detail=f"HubSpot synchronization failed: {str(exc)}"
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
