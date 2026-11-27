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

    payload = {"items": [{"designation": "2023 DW", "ip_cum": 0.001}], "ttl_hours": 24}
    put_resp = client.put("/cache/esa-risk", json=payload)
    assert put_resp.status_code == 200
    assert put_resp.json()["total"] == 1
    assert put_resp.json()["is_stale"] is False

    get_resp = client.get("/cache/esa-risk")
    assert get_resp.status_code == 200
    assert get_resp.json()["items"][0]["designation"] == "2023 DW"


def test_nasa_cache_upsert_and_get(client):
    resp = client.get("/cache/nasa-feed?start_date=2026-11-24&end_date=2026-11-26")
    assert resp.status_code == 404

    put_resp = client.put(
        "/cache/nasa-feed",
        json={
            "start_date": "2026-11-24",
            "end_date": "2026-11-26",
            "items": [{"neo_id": "3542519"}],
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
            "items": [{"neo_id": "3542519"}, {"neo_id": "9999999"}],
        },
    )
    assert put_resp_2.status_code == 200
    assert put_resp_2.json()["total"] == 2


def test_quote_and_policy_lifecycle(client):
    # 1. Crea preventivo
    q_resp = client.post(
        "/quotes",
        json={
            "coverage_amount": 100000.0,
            "term_months": 12,
            "risk_score": 0.02,
            "premium_amount": 49.90,
        },
    )
    assert q_resp.status_code == 201
    quote_id = q_resp.json()["id"]
    assert q_resp.json()["is_expired"] is False

    # 2. Crea polizza con PDF
    fake_pdf = b"%PDF-1.4 fake policy content"
    p_resp = client.post(
        "/policies",
        json={
            "user_id": "tg-12345",
            "quote_id": quote_id,
            "premium_amount": 49.90,
            "coverage_amount": 100000.0,
            "term_months": 12,
            "pdf_base64": base64.b64encode(fake_pdf).decode(),
        },
    )
    assert p_resp.status_code == 201
    policy_id = p_resp.json()["id"]
    assert p_resp.json()["status"] == "pending_signature"
    assert p_resp.json()["has_pdf"] is True

    # 3. Scarica PDF
    pdf_resp = client.get(f"/policies/{policy_id}/pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content == fake_pdf

    # 4. Firma polizza
    sign_resp = client.patch(f"/policies/{policy_id}/status", json={"status": "signed"})
    assert sign_resp.status_code == 200
    assert sign_resp.json()["status"] == "signed"
    assert sign_resp.json()["signed_at"] is not None

    # 5. Lista polizze utente
    list_resp = client.get("/policies?user_id=tg-12345")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1