from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def _esa_policy_payload():
    return {
        "id": str(uuid4()),
        "quote_id": str(uuid4()),
        "user_id": str(uuid4()),
        "policy_type": "esa",
        "total_premium": 143.2,
        "coverage_start_date": "2030-05-01",
        "coverage_end_date": "2030-05-03",
        "created_at": "2026-12-01T10:00:00Z",
        "expires_at": "2030-05-03T23:59:59Z",
        "status": "active",
        "coverage": {
            "total_premium": 143.2,
            "coverage_start_date": "2030-05-01",
            "coverage_end_date": "2030-05-03",
            "items": [
                {
                    "insurance_type": "exact",
                    "coverage_amount": 100000.0,
                    "coverage_type": 1,
                    "coverage_start_date": "2030-05-01",
                    "coverage_end_date": "2030-05-03",
                    "premium": 143.2,
                    "insured_subject": {
                        "first_name": "Samantha",
                        "last_name": "Cristoforetti",
                        "birth_place": "Milan",
                        "birth_date": "1977-04-26",
                        "tax_code": "CRSSNT77D66F205X",
                    },
                    "object": {
                        "designation": "2008JL3",
                        "name": "2008 JL3",
                        "diameter_m": 30.0,
                        "diameter_estimated": True,
                        "vi_max_at": "2030-05-02T12:00:00Z",
                        "impact_probability_max": 0.0001,
                        "palermo_scale_max": -2.5,
                        "torino_scale": 0,
                        "velocity_km_s": 12.0,
                        "years_range": "2027-2077",
                        "impact_probability_cum": 0.0002,
                        "palermo_scale_cum": -2.1,
                    },
                }
            ],
        },
    }


def _range_policy_payload():
    return {
        "id": str(uuid4()),
        "quote_id": str(uuid4()),
        "user_id": str(uuid4()),
        "policy_type": "range",
        "total_premium": 59.9,
        "coverage_start_date": "2027-01-01",
        "coverage_end_date": "2027-01-05",
        "created_at": "2026-12-01T10:00:00Z",
        "expires_at": "2027-01-05T23:59:59Z",
        "status": "active",
        "coverage": {
            "total_premium": 59.9,
            "coverage_amount": 250000.0,
            "coverage_type": 2,
            "coverage_start_date": "2027-01-01",
            "coverage_end_date": "2027-01-05",
            "duration_days": 5,
            "insured_subject": {
                "address": "Via Roma 10",
                "city": "Milan",
                "postal_code": "20121",
            },
            "nasa_items": [
                {
                    "insurance_type": "range",
                    "premium": 59.9,
                    "object": {
                        "neo_id": "2101955",
                        "name": "101955 Bennu (1999 RQ36)",
                        "is_potentially_hazardous": True,
                        "estimated_diameter_m_min": 241.3,
                        "estimated_diameter_m_max": 539.56,
                        "close_approach_at": "2027-01-03T10:00:00Z",
                        "miss_distance_km": 27370848.64,
                        "miss_distance_lunar": 71.17,
                        "relative_velocity_km_s": 4.47,
                        "orbiting_body": "Earth",
                    },
                }
            ],
            "esa_items": [],
        },
    }


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_generate_esa_policy_pdf(client):
    payload = _esa_policy_payload()
    resp = client.post("/generate", json=payload)

    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert payload["id"] in resp.headers["content-disposition"]
    assert resp.content.startswith(b"%PDF")


def test_generate_range_policy_pdf(client):
    payload = _range_policy_payload()
    resp = client.post("/generate", json=payload)

    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert resp.content.startswith(b"%PDF")


def test_generate_pdf_rejects_invalid_payload(client):
    resp = client.post("/generate", json={"id": "not-a-uuid"})
    assert resp.status_code == 422
