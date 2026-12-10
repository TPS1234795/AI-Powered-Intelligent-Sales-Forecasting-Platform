
from datetime import datetime
import models

SUPPORTED_CRM = {
    "salesforce",
    "hubspot",
    "generic"
}


def sync_contacts(db, platform: str, records: list) -> dict:

    if platform not in SUPPORTED_CRM:
        raise ValueError(
            f"Unsupported CRM platform. Choose one of {sorted(SUPPORTED_CRM)}"
        )

    created = 0
    updated = 0

    for item in records:

        data = (
            item.model_dump()
            if hasattr(item, "model_dump")
            else dict(item)
        )

        external_id = str(data.pop("external_id"))

        status = data.get("lead_status") or "New"

        if status not in models.STAGES:
            status = "New"

        mapping = (
            db.query(models.CRMContactMapping)
            .filter_by(
                crm_platform=platform,
                external_id=external_id
            )
            .first()
        )

        lead = (
            db.get(models.Lead, mapping.lead_id)
            if mapping else None
        )

        if lead is None:

            if data.get("email"):
                lead = db.query(models.Lead).filter(
                    models.Lead.email == data["email"]
                ).first()

            if lead:
                updated += 1

            else:
                lead = models.Lead(
                    company_name=data["company_name"]
                )
                db.add(lead)
                created += 1

        else:
            updated += 1

        fields = [
            "company_name",
            "industry",
            "contact_name",
            "contact_title",
            "email",
            "phone",
            "website",
            "notes"
        ]

        for key in fields:
            if key in data and data[key] is not None:
                setattr(lead, key, data[key])

        lead.lead_status = status

        db.flush()

        if mapping is None:

            mapping = models.CRMContactMapping(
                lead_id=lead.lead_id,
                crm_platform=platform,
                external_id=external_id
            )

            db.add(mapping)

        else:
            mapping.lead_id = lead.lead_id
            mapping.last_synced_at = datetime.utcnow()
            mapping.sync_status = "synced"

    db.commit()

    log = models.CRMSyncLog(
        crm_platform=platform,
        direction="inbound",
        status="success",
        records_received=len(records),
        records_created=created,
        records_updated=updated
    )

    db.add(log)
    db.commit()

    return {
        "platform": platform,
        "status": "success",
        "records_received": len(records),
        "records_created": created,
        "records_updated": updated,
        "sync_id": log.sync_id
    }
