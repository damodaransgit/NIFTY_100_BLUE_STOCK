import pytest
from fastapi.testclient import TestClient
from src.api.sprint6_main import app

client = TestClient(app)

def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert "db_row_counts" in response.json()

def test_companies_list():
    response = client.get("/api/v1/companies")
    assert response.status_code == 200
    assert len(response.json()) > 0

def test_company_detail():
    response = client.get("/api/v1/companies/TCS")
    assert response.status_code == 200
    assert response.json()["id"] == "TCS"

def test_company_invalid():
    response = client.get("/api/v1/companies/INVALID_TICKER")
    assert response.status_code == 404

def test_screener():
    response = client.get("/api/v1/screener?min_roe=15")
    assert response.status_code == 200

def test_sectors():
    response = client.get("/api/v1/sectors")
    assert response.status_code == 200
