from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.neo import EsaRiskObject, EsaRiskResponse, NasaCloseApproachObject, NasaCloseApproachesResponse
from app.services import auth_client, data_service_client

USER_ID = str(uuid4())
OTHER_USER_ID = str(uuid4())
QUOTE_ID = str(uuid4())
POLICY_ID = str(uuid4())

PERSON_SUBJECT = {
    "first_name": "Samantha",
    "last_name": "Cristoforetti",
    "birth_place": "Milan",
    "birth_date": "1977-04-26",
    "tax_code": "CRSSNT77D66F205X",
}

ESA_OBJ = EsaRiskObject(
    designation="2008JL3",
    name="2008 JL3",
    diameter_m=30.0,
    diameter_estimated=True,
    vi_max_at="2030-05-02T12:00:00Z",
    impact_probability_max=0.0001,
    palermo_scale_max=-2.5,
    torino_scale=0,
    velocity_km_s=12.0,
    years_range="2027-2077",
    impact_probability_cum=0.0002,
    palermo_scale_cum=-2.1,
)

NASA_OBJ = NasaCloseApproachObject(
    neo_id="2101955",
    name="101955 Bennu (1999 RQ36)",
    is_potentially_hazardous=True,
    estimated_diameter_m_min=241.3,
    estimated_diameter_m_max=539.56,
    close_approach_at="2030-05-02T12:00:00Z",
    miss_distance_km=27370848.64,
    miss_distance_lunar=71.17,
    relative_velocity_km_s=4.47,
    orbiting_body="Earth",
)


def _esa_quote_response(user_id: str | None = None) -> dict:
    now = datetime.now(timezone.utc)
    return {
        "id": QUOTE_ID,
        "user_id": user_id,
        "quote_type": "esa",
        "total_premium": 143.2,
        "created_at": now.isoformat(),
        "expires_at": (now + timedelta(minutes=30)).isoformat(),
        "status": "open",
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
                    "insured_subject": PERSON_SUBJECT,
                    "object": ESA_OBJ.model_dump(mode="json"),
                }
            ],
        },
    }


def _policy_response(user_id: str = USER_ID) -> dict:
    quote = _esa_quote_response(user_id=user_id)
    return {
        "id": POLICY_ID,
        "quote_id": QUOTE_ID,
        "user_id": user_id,
        "policy_type": "esa",
        "total_premium": 143.2,
        "coverage_start_date": "2030-05-01",
        "coverage_end_date": "2030-05-03",
        "created_at": quote["created_at"],
        "expires_at": "2030-05-03T23:59:59Z",
        "status": "active",
        "coverage": quote["coverage"],
    }


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_create_esa_quote_anonymous(monkeypatch, client):
    monkeypatch.setattr(
        "app.services.neo_orchestrator.get_esa_risk_list",
        AsyncMock(
            return_value=EsaRiskResponse(
                source="cache",
                stale=False,
                fetched_at=datetime.now(timezone.utc),
                total=1,
                items=[ESA_OBJ],
            )
        ),
    )
    monkeypatch.setattr(
        "app.services.premium_client.calculate_esa",
        AsyncMock(return_value=_esa_quote_response()["coverage"]),
    )
    save_mock = AsyncMock(return_value=_esa_quote_response(user_id=None))
    monkeypatch.setattr("app.services.data_service_client.save_quote", save_mock)

    resp = client.post(
        "/quotes/esa",
        json={
            "items": [
                {
                    "designation": "2008JL3",
                    "insurance_type": "exact",
                    "coverage_amount": 100000.0,
                    "coverage_type": 1,
                    "insured_subject": PERSON_SUBJECT,
                }
            ]
        },
    )

    assert resp.status_code == 200
    assert resp.json()["user_id"] is None
    saved_quote = save_mock.call_args.args[0]
    assert saved_quote.user_id is None


def test_create_esa_quote_authenticated(monkeypatch, client):
    monkeypatch.setattr(
        "app.dependencies.auth.get_current_user",
        AsyncMock(return_value={"id": USER_ID}),
    )
    monkeypatch.setattr(
        "app.services.neo_orchestrator.get_esa_risk_list",
        AsyncMock(
            return_value=EsaRiskResponse(
                source="cache",
                stale=False,
                fetched_at=datetime.now(timezone.utc),
                total=1,
                items=[ESA_OBJ],
            )
        ),
    )
    monkeypatch.setattr(
        "app.services.premium_client.calculate_esa",
        AsyncMock(return_value=_esa_quote_response(USER_ID)["coverage"]),
    )
    save_mock = AsyncMock(return_value=_esa_quote_response(user_id=USER_ID))
    monkeypatch.setattr("app.services.data_service_client.save_quote", save_mock)

    resp = client.post(
        "/quotes/esa",
        headers={"Authorization": "Bearer valid-token"},
        json={
            "items": [
                {
                    "designation": "2008JL3",
                    "insurance_type": "exact",
                    "coverage_amount": 100000.0,
                    "coverage_type": 1,
                    "insured_subject": PERSON_SUBJECT,
                }
            ]
        },
    )

    assert resp.status_code == 200
    assert resp.json()["user_id"] == USER_ID
    assert save_mock.call_args.args[0].user_id == USER_ID


def test_create_esa_quote_invalid_token_returns_401(monkeypatch, client):
    monkeypatch.setattr(
        "app.dependencies.auth.get_current_user",
        AsyncMock(side_effect=auth_client.AuthServiceAuthError("Invalid token")),
    )

    resp = client.post(
        "/quotes/esa",
        headers={"Authorization": "Bearer bad-token"},
        json={
            "items": [
                {
                    "designation": "2008JL3",
                    "insurance_type": "exact",
                    "coverage_amount": 100000.0,
                    "coverage_type": 1,
                    "insured_subject": PERSON_SUBJECT,
                }
            ]
        },
    )

    assert resp.status_code == 401


def test_create_range_quote_rejects_mismatched_subject(client):
    resp = client.post(
        "/quotes/range",
        json={
            "start_date": "2030-05-01",
            "end_date": "2030-05-03",
            "coverage_amount": 100000.0,
            "coverage_type": 1,
            "insured_subject": {"address": "Via Roma 10"},
        },
    )
    assert resp.status_code == 422


def test_create_range_quote_success(monkeypatch, client):
    monkeypatch.setattr(
        "app.services.neo_orchestrator.get_nasa_close_approaches",
        AsyncMock(
            return_value=NasaCloseApproachesResponse(
                source="cache",
                stale=False,
                start_date="2030-05-01",
                end_date="2030-05-03",
                fetched_at=datetime.now(timezone.utc),
                total=1,
                items=[NASA_OBJ],
            )
        ),
    )
    monkeypatch.setattr(
        "app.services.neo_orchestrator.get_esa_risk_list",
        AsyncMock(
            return_value=EsaRiskResponse(
                source="cache",
                stale=False,
                fetched_at=datetime.now(timezone.utc),
                total=0,
                items=[],
            )
        ),
    )
    monkeypatch.setattr(
        "app.services.premium_client.calculate_nasa",
        AsyncMock(
            return_value={
                "total_premium": 45.0,
                "items": [{"insurance_type": "range", "premium": 45.0, "object": NASA_OBJ.model_dump(mode="json")}],
            }
        ),
    )
    range_resp = {
        **_esa_quote_response(user_id=None),
        "quote_type": "range",
        "total_premium": 45.0,
        "coverage": {
            "total_premium": 45.0,
            "coverage_amount": 100000.0,
            "coverage_type": 1,
            "coverage_start_date": "2030-05-01",
            "coverage_end_date": "2030-05-03",
            "duration_days": 3,
            "insured_subject": PERSON_SUBJECT,
            "nasa_items": [{"insurance_type": "range", "premium": 45.0, "object": NASA_OBJ.model_dump(mode="json")}],
            "esa_items": [],
        },
    }
    monkeypatch.setattr("app.services.data_service_client.save_quote", AsyncMock(return_value=range_resp))

    resp = client.post(
        "/quotes/range",
        json={
            "start_date": "2030-05-01",
            "end_date": "2030-05-03",
            "coverage_amount": 100000.0,
            "coverage_type": 1,
            "insured_subject": PERSON_SUBJECT,
        },
    )
    assert resp.status_code == 200
    assert resp.json()["quote_type"] == "range"


def test_list_quotes_requires_auth(client):
    assert client.get("/quotes").status_code == 401


def test_list_quotes_authenticated(monkeypatch, client):
    monkeypatch.setattr(
        "app.dependencies.auth.get_current_user",
        AsyncMock(return_value={"id": USER_ID}),
    )
    monkeypatch.setattr(
        "app.services.data_service_client.list_quotes",
        AsyncMock(return_value=[_esa_quote_response(user_id=USER_ID)]),
    )

    resp = client.get("/quotes", headers={"Authorization": "Bearer valid"})
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_get_quote_ownership_rules(monkeypatch, client):
    # Anonymous quote readable without auth
    monkeypatch.setattr(
        "app.services.data_service_client.get_quote",
        AsyncMock(return_value=_esa_quote_response(user_id=None)),
    )
    assert client.get(f"/quotes/{QUOTE_ID}").status_code == 200

    # Owned quote hidden without auth (404)
    monkeypatch.setattr(
        "app.services.data_service_client.get_quote",
        AsyncMock(return_value=_esa_quote_response(user_id=USER_ID)),
    )
    assert client.get(f"/quotes/{QUOTE_ID}").status_code == 404

    # Owned quote hidden from another user (404)
    monkeypatch.setattr(
        "app.dependencies.auth.get_current_user",
        AsyncMock(return_value={"id": OTHER_USER_ID}),
    )
    assert client.get(f"/quotes/{QUOTE_ID}", headers={"Authorization": "Bearer other"}).status_code == 404

    # Owned quote accessible to owner (200)
    monkeypatch.setattr(
        "app.dependencies.auth.get_current_user",
        AsyncMock(return_value={"id": USER_ID}),
    )
    assert client.get(f"/quotes/{QUOTE_ID}", headers={"Authorization": "Bearer owner"}).status_code == 200


def test_policies_require_auth(client):
    assert client.post("/policies", json={"quote_id": QUOTE_ID}).status_code == 401
    assert client.get("/policies").status_code == 401
    assert client.get(f"/policies/{POLICY_ID}").status_code == 401
    assert client.get(f"/policies/{POLICY_ID}/pdf").status_code == 401


def test_create_policy_and_propagate_conflict(monkeypatch, client):
    monkeypatch.setattr(
        "app.dependencies.auth.get_current_user",
        AsyncMock(return_value={"id": USER_ID}),
    )
    monkeypatch.setattr(
        "app.services.data_service_client.create_policy",
        AsyncMock(return_value=_policy_response(USER_ID)),
    )

    resp = client.post(
        "/policies",
        headers={"Authorization": "Bearer owner"},
        json={"quote_id": QUOTE_ID},
    )
    assert resp.status_code == 201
    assert resp.json()["id"] == POLICY_ID

    monkeypatch.setattr(
        "app.services.data_service_client.create_policy",
        AsyncMock(
            side_effect=data_service_client.DataServiceValidationError(
                status_code=409,
                detail="Quote already converted",
                error_code="quote_not_open",
            )
        ),
    )
    conflict = client.post(
        "/policies",
        headers={"Authorization": "Bearer owner"},
        json={"quote_id": QUOTE_ID},
    )
    assert conflict.status_code == 409


def test_get_policy_and_pdf_ownership(monkeypatch, client):
    monkeypatch.setattr(
        "app.services.data_service_client.get_policy",
        AsyncMock(return_value=_policy_response(USER_ID)),
    )
    monkeypatch.setattr(
        "app.services.pdf_client.generate_policy_pdf",
        AsyncMock(return_value=b"%PDF-1.4 fake"),
    )

    # Wrong user gets 404
    monkeypatch.setattr(
        "app.dependencies.auth.get_current_user",
        AsyncMock(return_value={"id": OTHER_USER_ID}),
    )
    assert client.get(f"/policies/{POLICY_ID}", headers={"Authorization": "Bearer other"}).status_code == 404
    assert client.get(f"/policies/{POLICY_ID}/pdf", headers={"Authorization": "Bearer other"}).status_code == 404

    # Owner gets 200
    monkeypatch.setattr(
        "app.dependencies.auth.get_current_user",
        AsyncMock(return_value={"id": USER_ID}),
    )
    assert client.get(f"/policies/{POLICY_ID}", headers={"Authorization": "Bearer owner"}).status_code == 200
    pdf_resp = client.get(f"/policies/{POLICY_ID}/pdf", headers={"Authorization": "Bearer owner"})
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")
