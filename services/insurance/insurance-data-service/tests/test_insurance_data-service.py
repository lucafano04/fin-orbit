import base64

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_esa_cache_miss_then_put_and_get(client):
    assert client.get("/cache/esa-risk").status_code == 404

    payload = {
        "items": [
            {
                "designation": "65803",
                "name": "Didymos",
                "diameter_m": 1100.0,
                "diameter_estimated": True,
                "vi_max_at": "1988-10-30T06:42:12Z",
                "impact_probability_max": 0.28064212,
                "palermo_scale_max": 6.79,
                "torino_scale": 9,
                "velocity_km_s": 12.68,
                "years_range": "1984-2077",
                "impact_probability_cum": 0.7003451,
                "palermo_scale_cum": 7.69,
            }
        ],
        "ttl_hours": 24,
    }
    put_resp = client.put("/cache/esa-risk", json=payload)
    assert put_resp.status_code == 200
    assert put_resp.json()["total"] == 1
    assert put_resp.json()["is_stale"] is False

    get_resp = client.get("/cache/esa-risk")
    assert get_resp.status_code == 200
    assert get_resp.json()["items"][0]["designation"] == "65803"


def test_esa_cache_supports_limit_and_offset(client):
    payload = {
        "items": [
            {
                "designation": "A3",
                "name": "Asteroid A3",
                "diameter_m": 1100.0,
                "diameter_estimated": True,
                "vi_max_at": "1988-10-30T06:42:12Z",
                "impact_probability_max": 0.28064212,
                "palermo_scale_max": 6.79,
                "torino_scale": 9,
                "velocity_km_s": 12.68,
                "years_range": "1984-2077",
                "impact_probability_cum": 0.7003451,
                "palermo_scale_cum": 7.69,
            },
            {
                "designation": "A1",
                "name": "Asteroid A1",
                "diameter_m": 1100.0,
                "diameter_estimated": True,
                "vi_max_at": "1988-10-28T06:42:12Z",
                "impact_probability_max": 0.28064212,
                "palermo_scale_max": 6.79,
                "torino_scale": 9,
                "velocity_km_s": 12.68,
                "years_range": "1984-2077",
                "impact_probability_cum": 0.7003451,
                "palermo_scale_cum": 7.69,
            },
            {
                "designation": "A2",
                "name": "Asteroid A2",
                "diameter_m": 1100.0,
                "diameter_estimated": True,
                "vi_max_at": "1988-10-29T06:42:12Z",
                "impact_probability_max": 0.28064212,
                "palermo_scale_max": 6.79,
                "torino_scale": 9,
                "velocity_km_s": 12.68,
                "years_range": "1984-2077",
                "impact_probability_cum": 0.7003451,
                "palermo_scale_cum": 7.69,
            },
        ],
        "ttl_hours": 24,
    }
    put_resp = client.put("/cache/esa-risk", json=payload)
    assert put_resp.status_code == 200

    get_resp = client.get("/cache/esa-risk?limit=1&offset=1")
    assert get_resp.status_code == 200
    body = get_resp.json()
    assert body["total"] == 3
    assert [item["designation"] for item in body["items"]] == ["A2"]


def test_nasa_cache_upsert_and_get(client):
    resp = client.get("/cache/nasa-feed?start_date=2026-11-24&end_date=2026-11-26")
    assert resp.status_code == 404

    put_resp = client.put(
        "/cache/nasa-feed",
        json={
            "start_date": "2026-11-24",
            "end_date": "2026-11-26",
            "items": [
                {
                    "neo_id": "3542519",
                    "name": "3542519 (2010 DU1)",
                    "is_potentially_hazardous": True,
                    "estimated_diameter_m_min": 241.30,
                    "estimated_diameter_m_max": 539.56,
                    "close_approach_at": "2026-11-24T10:30:00Z",
                    "miss_distance_km": 27370848.64,
                    "miss_distance_lunar": 71.17,
                    "relative_velocity_km_s": 4.47,
                    "orbiting_body": "Earth",
                }
            ],
        },
    )
    assert put_resp.status_code == 200
    assert put_resp.json()["total"] == 1

    # Upsert sullo stesso range aggiorna senza errori di unicità
    put_resp_2 = client.put(
        "/cache/nasa-feed",
        json={
            "start_date": "2026-11-24",
            "end_date": "2026-11-26",
            "items": [
                {
                    "neo_id": "3542519",
                    "name": "3542519 (2010 DU1)",
                    "is_potentially_hazardous": True,
                    "estimated_diameter_m_min": 241.30,
                    "estimated_diameter_m_max": 539.56,
                    "close_approach_at": "2026-11-24T10:30:00Z",
                    "miss_distance_km": 27370848.64,
                    "miss_distance_lunar": 71.17,
                    "relative_velocity_km_s": 4.47,
                    "orbiting_body": "Earth",
                },
                {
                    "neo_id": "9999999",
                    "name": "9999999 (Test NEO)",
                    "is_potentially_hazardous": False,
                    "estimated_diameter_m_min": 50.0,
                    "estimated_diameter_m_max": 120.0,
                    "close_approach_at": "2026-11-26T15:00:00Z",
                    "miss_distance_km": 50000000.0,
                    "miss_distance_lunar": 130.0,
                    "relative_velocity_km_s": 6.2,
                    "orbiting_body": "Earth",
                },
            ],
        },
    )
    assert put_resp_2.status_code == 200
    assert put_resp_2.json()["total"] == 2


def test_quote_and_policy_lifecycle(client):
    user_id = "53cb3100-ea1a-48b6-beef-b9e4f90fab36"

    # 1. Create quote matching current QuoteCreate schema
    q_resp = client.post(
        "/quotes",
        json={
            "quote_type": "esa",
            "total_premium": 143.2,
            "user_id": user_id,
            "ttl_minutes": 30,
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
        },
    )
    assert q_resp.status_code == 201
    quote = q_resp.json()
    quote_id = quote["id"]
    assert quote["status"] == "open"
    assert quote["user_id"] == user_id

    # 2. List quotes for user
    q_list = client.get(f"/quotes?user_id={user_id}")
    assert q_list.status_code == 200
    assert len(q_list.json()) == 1

    # 3. Convert quote to policy
    p_resp = client.post(
        "/policies",
        json={"quote_id": quote_id, "user_id": user_id},
    )
    assert p_resp.status_code == 201
    policy = p_resp.json()
    policy_id = policy["id"]
    assert policy["status"] == "active"
    assert policy["coverage_start_date"] == "2030-05-01"
    assert policy["coverage_end_date"] == "2030-05-03"

    # 4. Re-converting the same quote returns 409 Conflict
    dup_resp = client.post(
        "/policies",
        json={"quote_id": quote_id, "user_id": user_id},
    )
    assert dup_resp.status_code == 409

    # 5. List and get policies for user
    list_resp = client.get(f"/policies?user_id={user_id}")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    get_resp = client.get(f"/policies/{policy_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == policy_id


def test_expired_policy_status_is_updated_on_read(client):
    from datetime import datetime, timedelta, timezone
    from uuid import UUID
    from app.core.database import get_db
    from app.models import Policy

    user_id = "53cb3100-ea1a-48b6-beef-b9e4f90fab36"

    # Create a quote and convert it to a policy
    q_resp = client.post(
        "/quotes",
        json={
            "quote_type": "esa",
            "total_premium": 100.0,
            "user_id": user_id,
            "ttl_minutes": 30,
            "coverage": {
                "total_premium": 100.0,
                "coverage_start_date": "2020-01-01",
                "coverage_end_date": "2020-01-03",
                "items": [
                    {
                        "insurance_type": "exact",
                        "coverage_amount": 50000.0,
                        "coverage_type": 1,
                        "coverage_start_date": "2020-01-01",
                        "coverage_end_date": "2020-01-03",
                        "premium": 100.0,
                        "object": {
                            "designation": "2020EX",
                            "name": "2020 EX",
                            "diameter_m": 20.0,
                            "diameter_estimated": True,
                            "vi_max_at": "2020-01-02T12:00:00Z",
                            "impact_probability_max": 0.0001,
                            "palermo_scale_max": -2.5,
                            "torino_scale": 0,
                            "velocity_km_s": 12.0,
                            "years_range": "2020-2025",
                            "impact_probability_cum": 0.0002,
                            "palermo_scale_cum": -2.1,
                        },
                    }
                ],
            },
        },
    )
    assert q_resp.status_code == 201
    p_resp = client.post("/policies", json={"quote_id": q_resp.json()["id"], "user_id": user_id})
    assert p_resp.status_code == 201
    policy_id = p_resp.json()["id"]
    assert p_resp.json()["status"] == "active"

    # Reading the expired policy updates its status to "expired"
    get_resp = client.get(f"/policies/{policy_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["status"] == "expired"

    # Persisted in DB as "expired"
    list_resp = client.get(f"/policies?user_id={user_id}")
    assert list_resp.status_code == 200
    assert list_resp.json()[0]["status"] == "expired"