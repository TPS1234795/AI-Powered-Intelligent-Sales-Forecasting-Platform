
"""
HubSpot API routes for SalesGenie AI.

Endpoints:
1. GET  /api/integrations/hubspot/status
2. GET  /api/integrations/hubspot/contacts
3. POST /api/integrations/hubspot/sync
"""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

import models
from database import get_db
from services.hubspot import check_connection, get_contacts


router = APIRouter(
    prefix="/api/integrations/hubspot",
    tags=["Milestone 3 - HubSpot Integration"]
)


# ---------------------------------------------------------
# 1. CHECK HUBSPOT CONNECTION
# ---------------------------------------------------------

@router.get("/status")
def hubspot_status():

    result = check_connection()

    if not result.get("connected"):
        raise HTTPException(
            status_code=503,
            detail=result.get("message", "HubSpot connection failed")
        )

    return result


# ---------------------------------------------------------
# 2. GET HUBSPOT CONTACTS
# ---------------------------------------------------------

@router.get("/contacts")
def hubspot_contacts(
    limit: int = Query(default=50, ge=1, le=500)
):

    try:
        contacts = get_contacts(limit=limit)

        return {
            "provider": "hubspot",
            "total_contacts": len(contacts),
            "contacts": contacts
        }

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Unable to fetch HubSpot contacts: {str(exc)}"
        )


# ---------------------------------------------------------
# 3. SYNC HUBSPOT CONTACTS INTO SALESGENIE
# ---------------------------------------------------------

@router.post("/sync")
def sync_hubspot_contacts(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db)
):

    try:
        contacts = get_contacts(limit=limit)

        received = len(contacts)
        created = 0
        updated = 0

        for contact in contacts:

            external_id = contact.get("external_id")
            email = contact.get("email")

            if not external_id:
                continue

            mapping = db.query(
                models.CRMContactMapping
            ).filter(
                models.CRMContactMapping.crm_platform == "hubspot",
                models.CRMContactMapping.external_id == str(external_id)
            ).first()

            lead = None

            if mapping:
                lead = db.query(models.Lead).filter(
                    models.Lead.lead_id == mapping.lead_id
                ).first()

            # If there is no mapping, try matching by email.
            if not lead and email:
                lead = db.query(models.Lead).filter(
                    models.Lead.email == email
                ).first()

            if lead:
                # Update existing lead.
                lead.contact_name = (
                    contact.get("contact_name")
                    or lead.contact_name
                )

                lead.email = email or lead.email
                lead.phone = contact.get("phone") or lead.phone
                lead.company_name = (
                    contact.get("company_name")
                    or lead.company_name
                )
                lead.contact_title = (
                    contact.get("contact_title")
                    or lead.contact_title
                )
                lead.website = (
                    contact.get("website")
                    or lead.website
                )
                lead.location = (
                    contact.get("location")
                    or lead.location
                )
                lead.industry = (
                    contact.get("industry")
                    or lead.industry
                )

                lead.updated_at = datetime.utcnow()
                updated += 1

            else:
                # Create a new lead.
                lead = models.Lead(
                    company_name=(
                        contact.get("company_name")
                        or "Unknown Company"
                    ),
                    contact_name=contact.get("contact_name"),
                    email=email,
                    phone=contact.get("phone"),
                    contact_title=contact.get("contact_title"),
                    website=contact.get("website"),
                    location=contact.get("location"),
                    industry=contact.get("industry"),
                    lead_status="New"
                )

                db.add(lead)
                db.flush()
                created += 1

            # Create or update the CRM mapping.
            if mapping:
                mapping.sync_status = "synced"
                mapping.last_synced_at = datetime.utcnow()

            else:
                mapping = models.CRMContactMapping(
                    lead_id=lead.lead_id,
                    crm_platform="hubspot",
                    external_id=str(external_id),
                    sync_status="synced",
                    last_synced_at=datetime.utcnow()
                )

                db.add(mapping)

        # Save sync history.
        sync_log = models.CRMSyncLog(
            crm_platform="hubspot",
            direction="inbound",
            status="success",
            records_received=received,
            records_created=created,
            records_updated=updated
        )

        db.add(sync_log)
        db.commit()

        return {
            "message": "HubSpot contacts synchronized successfully",
            "provider": "hubspot",
            "records_received": received,
            "records_created": created,
            "records_updated": updated
        }

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"HubSpot synchronization failed: {str(exc)}"
        )
