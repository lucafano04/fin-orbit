from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def _future_esa_object(designation: str = "2029PDC", years_ahead: int = 3):
    future_dt = datetime.now(timezone.utc) + timedelta(days=365 * years_ahead)
    start_year = future_dt.year
    end_year = start_year + 5
    return {
        "designation": designation,
        "name": f"Asteroid {designation}",
        "diameter_m": 250.0,
        "diameter_estimated": True,
        "vi_max_at": future_dt.isoformat(),
        "impact_probability_max": 0.001,
        "palermo_scale_max": -1.5,
        "torino_scale": 1,
        "velocity_km_s": 14.2,
        "years_range": f"{start_year}-{end_year}",
        "impact_probability_cum": 0.005,
        "palermo_scale_cum": -1.2,
    }


def _nasa_object():
    future_dt = datetime.now(timezone.utc) + timedelta(days=2)
    return {
        "neo_id": "2101955",
        "name": "101955 Bennu (1999 RQ36)",
        "is_potentially_hazardous": True,
        "estimated_diameter_m_min": 241.3,
        "estimated_diameter_m_max": 539.56,
        "close_approach_at": future_dt.isoformat(),
        "miss_distance_km": 27370848.64,
        "miss_distance_lunar": 71.17,
        "relative_velocity_km_s": 4.47,
        "orbiting_body": "Earth",
    }


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_calculate_esa_exact_sets_coverage_dates_and_premium(client):
    esa_obj = _future_esa_object()
    impact_date = datetime.fromisoformat(esa_obj["vi_max_at"]).date()

    resp = client.post(
        "/calculate-esa",
        json={
            "items": [
                {
                    "insurance_type": "exact",
                    "coverage_amount": 100000.0,
                    "coverage_type": 1,
                    "object": esa_obj,
                }
            ]
        },
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["total_premium"] > 0
    assert len(body["items"]) == 1
    item = body["items"][0]
    assert item["coverage_start_date"] == (impact_date - timedelta(days=1)).isoformat()
    assert item["coverage_end_date"] == (impact_date + timedelta(days=1)).isoformat()
    assert body["coverage_start_date"] == item["coverage_start_date"]
    assert body["coverage_end_date"] == item["coverage_end_date"]


def test_calculate_esa_cum_uses_years_range(client):
    esa_obj = _future_esa_object()
    start_year, end_year = map(int, esa_obj["years_range"].split("-"))

    resp = client.post(
        "/calculate-esa",
        json={
            "items": [
                {
                    "insurance_type": "cum",
                    "coverage_amount": 100000.0,
                    "coverage_type": 2,
                    "object": esa_obj,
                }
            ]
        },
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["total_premium"] > 0
    assert body["coverage_start_date"] == date(start_year, 1, 1).isoformat()
    assert body["coverage_end_date"] == date(end_year, 12, 31).isoformat()


def test_calculate_esa_past_date_returns_400(client):
    esa_obj = _future_esa_object()
    esa_obj["vi_max_at"] = "1999-01-01T00:00:00Z"

    resp = client.post(
        "/calculate-esa",
        json={
            "items": [
                {
                    "insurance_type": "exact",
                    "coverage_amount": 50000.0,
                    "coverage_type": 1,
                    "object": esa_obj,
                }
            ]
        },
    )

    assert resp.status_code == 400
    assert resp.json()["error_code"] == "PAST_DATE_ERROR"


def test_calculate_esa_past_years_range_returns_400(client):
    esa_obj = _future_esa_object()
    esa_obj["years_range"] = "1990-2000"

    resp = client.post(
        "/calculate-esa",
        json={
            "items": [
                {
                    "insurance_type": "cum",
                    "coverage_amount": 50000.0,
                    "coverage_type": 3,
                    "object": esa_obj,
                }
            ]
        },
    )

    assert resp.status_code == 400
    assert resp.json()["error_code"] == "PAST_DATE_ERROR"


def test_calculate_nasa_range(client):
    start_date = (datetime.now(timezone.utc) + timedelta(days=1)).date()
    end_date = start_date + timedelta(days=3)

    resp = client.post(
        "/calculate-nasa",
        json={
            "coverage_amount": 100000.0,
            "coverage_type": 1,
            "coverage_start_date": start_date.isoformat(),
            "coverage_end_date": end_date.isoformat(),
            "duration_days": 4,
            "items": [
                {
                    "insurance_type": "range",
                    "object": _nasa_object(),
                }
            ],
        },
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["total_premium"] >= 0
    assert len(body["items"]) == 1
    assert body["items"][0]["insurance_type"] == "range"


def test_calculate_nasa_rejects_duration_over_7_days(client):
    start_dt = datetime.now(timezone.utc) + timedelta(days=1)
    end_dt = start_dt + timedelta(days=10)

    resp = client.post(
        "/calculate-nasa",
        json={
            "coverage_amount": 100000.0,
            "coverage_type": 1,
            "coverage_start_date": start_dt.isoformat(),
            "coverage_end_date": end_dt.isoformat(),
            "duration_days": 10,
            "items": [{"insurance_type": "range", "object": _nasa_object()}],
        },
    )

    assert resp.status_code == 422
