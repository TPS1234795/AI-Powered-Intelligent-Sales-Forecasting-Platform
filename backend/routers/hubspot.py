
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.hubspot import hubspot_service


router = APIRouter(
    prefix="/api/integrations/hubspot",
    tags=["Milestone 3 - HubSpot Integration"]
)


@router.get("/status")
def check_hubspot_connection():
    """
    Check HubSpot service key and API connection.
    """
    try:
        return hubspot_service.get_status()

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"HubSpot connection failed: {str(exc)}"
        )


@router.get("/contacts")
def get_hubspot_contacts(
    limit: int = Query(default=100, ge=1, le=100),
):
    """
    Fetch contacts from HubSpot without importing them.
    """
    try:
        contacts = hubspot_service.get_contacts(limit)

        return {
            "platform": "hubspot",
            "total_contacts": len(contacts),
            "contacts": contacts
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Unable to fetch HubSpot contacts: {str(exc)}"
        )


@router.post("/sync")
def sync_hubspot_contacts(
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Import HubSpot contacts into SalesGenie AI PostgreSQL.
    """
    try:
        return hubspot_service.pull_contacts(
            db=db,
            limit=limit
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=502,
            detail=f"HubSpot synchronization failed: {str(exc)}"
        )
