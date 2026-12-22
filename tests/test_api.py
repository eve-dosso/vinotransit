from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.fixture
def valid_payload():
    today = date.today()
    monday = today + timedelta(days=7 - today.weekday())

    return {
        "customer_type": "individual",
        "product_type": "champagne",
        "case_size": 6,
        "case_quantity": 2,
        "destination": "DE",
        "dispatch_date": monday.isoformat(),
        "delivery_service": "express",
        "insurance": True,
        "declared_value": 500,
    }


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_version(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "test-version")

    response = client.get("/version")

    assert response.status_code == 200
    assert response.json()["version"] == "test-version"


def test_destinations():
    response = client.get("/destinations")

    assert response.status_code == 200
    assert "FR" in response.json()["available"]
    assert "GB" in response.json()["standard_only"]
    assert "PT" in response.json()["coming_soon"]


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert "VinoTransit" in response.text


def test_successful_quotation(valid_payload):
    response = client.post("/shipping/quote", json=valid_payload)

    assert response.status_code == 200

    result = response.json()

    assert result["weight_kg"] == 22
    assert result["total_price"] == 76
    assert result["currency"] == "EUR"


@pytest.mark.parametrize(
    "field, value",
    [
        ("case_quantity", 0),
        ("case_size", 9),
        ("product_type", "beer"),
        ("customer_type", "unknown"),
        ("declared_value", -100),
    ],
)
def test_invalid_request(valid_payload, field, value):
    valid_payload[field] = value

    response = client.post("/shipping/quote", json=valid_payload)

    assert response.status_code == 422


@pytest.mark.parametrize(
    "field, value",
    [
        ("destination", "US"),
        ("destination", "CH"),
        ("destination", "PT"),
        ("case_quantity", 10),
        ("declared_value", 2500),
    ],
)
def test_business_rule_rejection(valid_payload, field, value):
    valid_payload[field] = value

    response = client.post("/shipping/quote", json=valid_payload)

    assert response.status_code == 400


def test_submit_request(valid_payload):
    response = client.post("/shipping/request", json=valid_payload)

    assert response.status_code == 200
    assert response.json()["status"] == "accepted"


def test_reject_invalid_submission(valid_payload):
    valid_payload["destination"] = "CH"

    response = client.post("/shipping/request", json=valid_payload)

    assert response.status_code == 400
