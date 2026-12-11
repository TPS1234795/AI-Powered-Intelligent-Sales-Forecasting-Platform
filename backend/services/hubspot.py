
import os
import requests

from dotenv import load_dotenv
from backend.services.crm_service import sync_contacts

load_dotenv()

HUBSPOT_BASE_URL = "https://api.hubapi.com"


class HubSpotService:

    def __init__(self):
        self.access_token = os.getenv("HUBSPOT_ACCESS_TOKEN")

    def get_headers(self):
        if not self.access_token:
            raise ValueError(
                "HUBSPOT_ACCESS_TOKEN is missing from .env"
            )

        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }

    def get_status(self):
        """Check whether HubSpot is connected."""

        response = requests.get(
            f"{HUBSPOT_BASE_URL}/crm/v3/objects/contacts",
            headers=self.get_headers(),
            params={"limit": 1},
            timeout=30
        )

        if not response.ok:
            raise RuntimeError(
                f"HubSpot connection failed: {response.text}"
            )

        return {
            "configured": True,
            "connected": True,
            "message": "HubSpot connected successfully"
        }

    def get_contacts(self, limit=100):
        """Fetch contacts from HubSpot."""

        response = requests.get(
            f"{HUBSPOT_BASE_URL}/crm/v3/objects/contacts",
            headers=self.get_headers(),
            params={
                "limit": min(max(limit, 1), 100),
                "properties": (
                    "firstname,lastname,email,phone,"
                    "company,jobtitle,website"
                )
            },
            timeout=30
        )

        if not response.ok:
            raise RuntimeError(
                f"Unable to fetch HubSpot contacts: {response.text}"
            )

        return response.json().get("results", [])

    def normalize_contact(self, contact):
        """Convert HubSpot contact into our CRM schema."""

        properties = contact.get("properties", {})

        first_name = properties.get("firstname") or ""
        last_name = properties.get("lastname") or ""

        company_name = properties.get("company") or "Unknown Company"

        return {
            "external_id": str(contact["id"]),
            "company_name": company_name,
            "contact_name": f"{first_name} {last_name}".strip() or None,
            "contact_title": properties.get("jobtitle"),
            "email": properties.get("email"),
            "phone": properties.get("phone"),
            "website": properties.get("website"),
            "lead_status": "New",
            "notes": "Imported from HubSpot"
        }

    def pull_contacts(self, db, limit=100):
        """Fetch HubSpot contacts and save them in PostgreSQL."""

        contacts = self.get_contacts(limit)

        normalized_records = [
            self.normalize_contact(contact)
            for contact in contacts
        ]

        result = sync_contacts(
            db,
            "hubspot",
            normalized_records
        )

        return {
            "crm_platform": "hubspot",
            "contacts_fetched": len(contacts),
            "sync_result": result
        }


hubspot_service = HubSpotService()
