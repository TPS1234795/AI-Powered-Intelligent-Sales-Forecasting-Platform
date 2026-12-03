
import os
import sys
import tempfile

# Create a temporary directory for testing
_tmp = tempfile.mkdtemp()

# Use a separate SQLite database for tests
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"

# Store ML models in a temporary folder
os.environ["MODEL_DIR"] = f"{_tmp}/models"

# Disable external AI and email services during testing
os.environ["LLM_PROVIDER"] = "none"
os.environ.pop("SMTP_HOST", None)

# Add the backend folder to Python's import path
sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

import pytest
from fastapi.testclient import TestClient

from main import app


# Create a reusable FastAPI test client
@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


# Create a sample lead for API tests
@pytest.fixture()
def lead_id(client):
    response = client.post(
        "/api/leads",
        json={
            "company_name": "Acme Robotics",
            "industry": "Manufacturing",
            "contact_name": "Dana Whit",
            "contact_title": "VP Operations",
            "email": "dana@acme.example",
            "company_size": "500-1000",
            "annual_revenue": "$90M",
            "funding_stage": "Series B",
            "tech_stack": ["AWS", "Python", "Docker"]
        }
    )

    assert response.status_code == 201

    return response.json()["lead_id"]
