
"""
HubSpot CRM integration service.

Handles HubSpot connection, contact retrieval,
and conversion of HubSpot contacts into SalesGenie format.
"""

import os
import httpx
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.hubapi.com"


def get_access_token() -> str:
    """Read the HubSpot private app access token."""

    token = (
        os.getenv("HUBSPOT_ACCESS_TOKEN")
        or os.getenv("HUBSPOT_PRIVATE_APP_TOKEN")
    )

    if not token:
        raise RuntimeError(
            "HubSpot access token is not configured. "
            "Add HUBSPOT_ACCESS_TOKEN to your .env file."
        )

    return token.strip()


def get_headers() -> dict:
    """Build authentication headers."""

    return {
        "Authorization": f"Bearer {get_access_token()}",
        "Content-Type": "application/json"
    }


def check_connection() -> dict:
    """Check whether SalesGenie can connect to HubSpot."""

    try:
        response = httpx.get(
            f"{BASE_URL}/crm/v3/objects/contacts",
            headers=get_headers(),
            params={"limit": 1},
            timeout=20
        )

        response.raise_for_status()

        return {
            "connected": True,
            "provider": "hubspot",
            "message": "HubSpot connection successful"
        }

    except httpx.HTTPStatusError as exc:
        return {
            "connected": False,
            "provider": "hubspot",
            "message": (
                f"HubSpot API error: "
                f"{exc.response.status_code}"
            )
        }

    except Exception as exc:
        return {
            "connected": False,
            "provider": "hubspot",
            "message": str(exc)
        }


def get_contacts(limit: int = 100) -> list:
    """
    Fetch contacts from HubSpot.

    Supports pagination and returns normalized contact records.
    """

    contacts = []
    after = None

    properties = [
        "firstname",
        "lastname",
        "email",
        "phone",
        "company",
        "jobtitle",
        "website",
        "city",
        "industry"
    ]

    while len(contacts) < limit:

        params = {
            "limit": min(100, limit - len(contacts)),
            "properties": ",".join(properties)
        }

        if after:
            params["after"] = after

        response = httpx.get(
            f"{BASE_URL}/crm/v3/objects/contacts",
            headers=get_headers(),
            params=params,
            timeout=30
        )

        response.raise_for_status()

        result = response.json()

        for item in result.get("results", []):

            props = item.get("properties", {})

            first_name = props.get("firstname") or ""
            last_name = props.get("lastname") or ""

            contacts.append({
                "external_id": item.get("id"),
                "contact_name": (
                    f"{first_name} {last_name}".strip()
                    or "Unknown"
                ),
                "email": props.get("email"),
                "phone": props.get("phone"),
                "company_name": props.get("company"),
                "contact_title": props.get("jobtitle"),
                "website": props.get("website"),
                "location": props.get("city"),
                "industry": props.get("industry")
            })

        paging = result.get("paging", {}).get("next")

        if not paging:
            break

        after = paging.get("after")

    return contacts


def pull_contacts(limit: int = 100) -> dict:
    """Pull HubSpot contacts into a response-ready result."""

    records = get_contacts(limit=limit)

    return {
        "provider": "hubspot",
        "records_received": len(records),
        "records": records
    }
