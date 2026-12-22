"""Read-only HubSpot client shared by contact previews and direct imports."""
from hashlib import sha256
import json
import os
from pathlib import Path

import httpx
from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError

from backend.schemas_m3 import CRMLeadPayload, HubSpotSelection
from backend.services.crm_service import sync_contacts

CONTACTS_URL = "https://api.hubapi.com/crm/v3/objects/contacts"
PROPERTIES = "firstname,lastname,email,phone,company,jobtitle,website"


def server_token():
    return os.getenv("HUBSPOT_ACCESS_TOKEN", "").strip()


class HubSpotAccessError(HTTPException):
    """The provider rejected this token or its contact permissions."""


class HubSpotService:
    def __init__(self, token):
        if not token:
            raise HTTPException(503, "No HubSpot token is configured on this server.")
        self._token = token

    async def _read(self, *, limit=100, after=None, external_id=None, check_only=False):
        url = CONTACTS_URL
        params = {"properties": "email" if check_only else PROPERTIES}
        if external_id:
            if after or not external_id.isascii() or not external_id.isdecimal() or len(external_id) > 200:
                raise HTTPException(422, "Choose one valid HubSpot record ID without a page cursor.")
            url += "/" + external_id
        else:
            params["limit"] = limit
            if after:
                params["after"] = after
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.get(
                    url, headers={"Authorization": f"Bearer {self._token}"}, params=params
                )
            # Never forward the provider body, request, or access token to the browser.
            if response.status_code == 401:
                raise HubSpotAccessError(502, "HubSpot rejected the token. Check that it is valid and has not expired.")
            if response.status_code == 403:
                raise HubSpotAccessError(502, "Grant the HubSpot key or app the crm.objects.contacts.read scope.")
            if response.status_code == 429:
                raise HTTPException(429, "HubSpot rate limit reached. Try again shortly.")
            if response.status_code == 404 and external_id:
                raise HTTPException(404, "Contact not found in this HubSpot account.")
            if not response.is_success:
                raise HTTPException(502, "HubSpot could not read contacts. Try again later.")
            data = response.json()
            if not isinstance(data, dict):
                raise ValueError
            if external_id:
                if str(data.get("id")) != external_id:
                    raise ValueError
                return [data], None
            rows = data.get("results")
            if not isinstance(rows, list):
                raise ValueError
            cursor = ((data.get("paging") or {}).get("next") or {}).get("after")
            return rows, str(cursor) if cursor is not None else None
        except (httpx.RequestError, ValueError, AttributeError):
            raise HTTPException(502, "Could not read contacts from HubSpot. Try again.") from None

    async def get_status(self):
        await self._read(limit=1, check_only=True)
        return {"configured": True, "connected": True, "message": "HubSpot contact access verified."}

    async def get_contacts(self, limit=100):
        rows, _ = await self._read(limit=limit)
        return rows

    @staticmethod
    def normalize_contact(row):
        if not isinstance(row, dict) or not isinstance(row.get("properties"), dict):
            return None
        contact_id = str(row.get("id", ""))
        if not contact_id.isascii() or not contact_id.isdecimal() or len(contact_id) > 200:
            return None

        def field(key, size):
            value = row["properties"].get(key)
            if isinstance(value, str):
                return value.strip()[:size] or None

        company = field("company", 200)
        name = " ".join(filter(None, (field("firstname", 120), field("lastname", 120))))[:120]
        email = field("email", 201)
        # A truncated address could silently identify the wrong lead.
        if email and len(email) > 200:
            email = None
        if not (company or name or email):
            return None
        return CRMLeadPayload(
            external_id=contact_id, company_name=company or name or email,
            company_name_inferred=not company, contact_name=name or None,
            contact_title=field("jobtitle", 120), email=email,
            phone=field("phone", 50), website=field("website", 200),
        )

    async def preview(self, *, limit=100, after=None, external_id=None):
        rows, cursor = await self._read(limit=limit, after=after, external_id=external_id)
        return self._page(rows, cursor)

    @classmethod
    def sample_preview(cls, external_id=None):
        fixture = Path(__file__).resolve().parents[1] / "data" / "hubspot-sample.json"
        rows = json.loads(fixture.read_text(encoding="utf-8"))
        if external_id:
            rows = [row for row in rows if row["id"] == external_id]
            if not rows:
                raise HTTPException(404, "Sample contact not found.")
        return cls._page(rows, None)

    @classmethod
    def _page(cls, rows, cursor):
        records = [record for row in rows if (record := cls.normalize_contact(row))]
        # A page can move or change while the user reviews it. Keep no contact cache.
        snapshot = json.dumps([record.model_dump() for record in records], sort_keys=True)
        return {
            "records": records, "skipped": len(rows) - len(records), "next": cursor,
            "page_version": sha256(snapshot.encode("utf-8")).hexdigest(),
        }

    @classmethod
    def import_selection(cls, db, page, selection: HubSpotSelection, *, sample=False):
        requested = set(selection.contact_ids)
        if len(requested) != len(selection.contact_ids):
            raise HTTPException(422, "Choose each contact only once.")
        records = [row for row in page["records"] if row.external_id in requested]
        if page["page_version"] != selection.page_version or len(records) != len(requested):
            raise HTTPException(409, "The contacts changed. Refresh the preview and review your selection.")
        return cls._save(db, records, sample=sample)

    @staticmethod
    def _save(db, records, *, sample=False):
        try:
            return sync_contacts(db, "hubspot", records, sample=sample)
        except ValueError as exc:
            db.rollback()
            raise HTTPException(422, str(exc)) from None
        except SQLAlchemyError:
            db.rollback()
            raise HTTPException(500, "HubSpot contacts could not be saved. Check the record IDs and retry.") from None

    async def pull_contacts(self, db, limit=100):
        page = await self.preview(limit=limit)
        result = self._save(db, page["records"])
        return {
            "crm_platform": "hubspot",
            "contacts_fetched": len(page["records"]) + page["skipped"],
            "skipped": page["skipped"],
            "sync_result": result,
        }
