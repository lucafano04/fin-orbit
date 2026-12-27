from datetime import date, datetime, timedelta
from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import neo_adapter_client
from app.schemas.neo import EsaRiskObject, NasaCloseApproachObject


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


ESA_ITEM = EsaRiskObject(
    designation="65803",
    name="Didymos",
    diameter_m=1100.0,
    diameter_estimated=True,
    vi_max_at="1988-10-30T06:42:12Z",
    impact_probability_max=0.28064212,
    palermo_scale_max=6.79,
    torino_scale=10,
    velocity_km_s=9.911,
    years_range="1984-2077",
    impact_probability_cum=0.7003451,
    palermo_scale_cum=7.69,    
)

NASA_ITEM = NasaCloseApproachObject(
    neo_id="2101955",
    name="101955 Bennu (1999 RQ36)",
    is_potentially_hazardous=True,
    estimated_diameter_m_min=241.30,
    estimated_diameter_m_max=539.56,
    close_approach_at="2049-03-07T19:37:00Z",
    miss_distance_km=27370848.64,
    miss_distance_lunar=71.17,
    relative_velocity_km_s=4.47,
    orbiting_body="Earth",
)

ESA_ITEM_DICT = ESA_ITEM.model_dump(mode="json")
NASA_ITEM_DICT = NASA_ITEM.model_dump(mode="json")


def esa_cache(*, stale=False, item=None):
    return {
        "fetched_at": f"{(datetime.now() - timedelta(days=3)).isoformat()}Z",
        "expires_at": f"{(datetime.now() + timedelta(hours=24)).isoformat()}Z",
        "is_stale": stale,
        "total": 1,
        "items": [ESA_ITEM_DICT if item is None else item],
    }


def nasa_cache(*, stale=False, item=None, start_date="2049-03-03", end_date="2049-03-07"):
    return {
        "start_date": start_date,
        "end_date": end_date,
        "fetched_at": f"{(datetime.now() - timedelta(days=3)).isoformat()}Z",
        "expires_at": f"{(datetime.now() + timedelta(hours=24)).isoformat()}Z",
        "is_stale": stale,
        "total": 1,
        "items": [NASA_ITEM_DICT if item is None else item],
    }


def test_esa_cache_hit(monkeypatch, client):
    get_cache = AsyncMock(return_value=esa_cache())
    fetch_esa = AsyncMock()
    monkeypatch.setattr("app.services.data_service_client.get_esa_cache", get_cache)
    monkeypatch.setattr("app.services.neo_adapter_client.fetch_esa_risk_list", fetch_esa)

    response = client.get(
        "/neos/esa-risk",
        headers={"X-Request-Id": "req-esa-cache"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "cache"
    assert body["stale"] is False
    assert body["total"] == 1
    assert body["items"][0]["designation"] == "65803"
    get_cache.assert_awaited_once_with(
        "req-esa-cache",
        designations=[],
        start_date=None,
        end_date=None,
        limit=None,
        offset=0,
    )
    fetch_esa.assert_not_awaited()


def test_esa_limit_and_offset_are_forwarded_to_cache(monkeypatch, client):
    get_cache = AsyncMock(return_value=esa_cache())
    fetch_esa = AsyncMock()
    monkeypatch.setattr("app.services.data_service_client.get_esa_cache", get_cache)
    monkeypatch.setattr("app.services.neo_adapter_client.fetch_esa_risk_list", fetch_esa)

    response = client.get(
        "/neos/esa-risk?limit=5&offset=2",
        headers={"X-Request-Id": "req-esa-pagination"},
    )

    assert response.status_code == 200
    get_cache.assert_awaited_once_with(
        "req-esa-pagination",
        designations=[],
        start_date=None,
        end_date=None,
        limit=5,
        offset=2,
    )
    fetch_esa.assert_not_awaited()


def test_esa_cache_miss_fetches_and_saves(monkeypatch, client):
    get_cache = AsyncMock(return_value=None)
    fetch_esa = AsyncMock(return_value=[ESA_ITEM_DICT])
    put_cache = AsyncMock(return_value=esa_cache())
    monkeypatch.setattr("app.services.data_service_client.get_esa_cache", get_cache)
    monkeypatch.setattr("app.services.neo_adapter_client.fetch_esa_risk_list", fetch_esa)
    monkeypatch.setattr("app.services.data_service_client.put_esa_cache", put_cache)

    response = client.get(
        "/neos/esa-risk",
        headers={"X-Request-Id": "req-esa-miss"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "esa-api"
    assert body["stale"] is False
    assert body["total"] == 1
    fetch_esa.assert_awaited_once_with("req-esa-miss")
    put_cache.assert_awaited_once_with([ESA_ITEM_DICT], "req-esa-miss")


def test_esa_force_refresh_bypasses_fresh_cache(monkeypatch, client):
    get_cache = AsyncMock(return_value=esa_cache())
    fetch_esa = AsyncMock(return_value=[ESA_ITEM_DICT])
    put_cache = AsyncMock(return_value=esa_cache())
    monkeypatch.setattr("app.services.data_service_client.get_esa_cache", get_cache)
    monkeypatch.setattr("app.services.neo_adapter_client.fetch_esa_risk_list", fetch_esa)
    monkeypatch.setattr("app.services.data_service_client.put_esa_cache", put_cache)

    response = client.get("/neos/esa-risk?force_refresh=true")

    assert response.status_code == 200
    assert response.json()["source"] == "esa-api"
    fetch_esa.assert_awaited_once()


def test_esa_stale_cache_is_used_when_upstream_fails(monkeypatch, client):
    monkeypatch.setattr(
        "app.services.data_service_client.get_esa_cache",
        AsyncMock(return_value=esa_cache(stale=True)),
    )
    monkeypatch.setattr(
        "app.services.neo_adapter_client.fetch_esa_risk_list",
        AsyncMock(side_effect=neo_adapter_client.UpstreamError("ESA unavailable")),
    )

    response = client.get("/neos/esa-risk")

    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "cache"
    assert body["stale"] is True


def test_esa_upstream_error_is_502_when_cache_missing(monkeypatch, client):
    monkeypatch.setattr(
        "app.services.data_service_client.get_esa_cache",
        AsyncMock(return_value=None),
    )
    monkeypatch.setattr(
        "app.services.neo_adapter_client.fetch_esa_risk_list",
        AsyncMock(side_effect=neo_adapter_client.UpstreamError("ESA unavailable")),
    )

    response = client.get(
        "/neos/esa-risk",
        headers={"X-Request-Id": "req-esa-error"},
    )

    assert response.status_code == 502
    assert response.json()["error"] == {
        "code": "upstream_error",
        "message": "ESA unavailable",
        "request_id": "req-esa-error",
    }


def test_nasa_cache_hit(monkeypatch, client):
    get_cache = AsyncMock(return_value=nasa_cache(start_date="2049-03-07", end_date="2049-03-07"))
    fetch_nasa = AsyncMock()
    monkeypatch.setattr("app.services.data_service_client.get_nasa_cache", get_cache)
    monkeypatch.setattr(
        "app.services.neo_adapter_client.fetch_nasa_close_approaches", fetch_nasa
    )

    response = client.get(
        "/neos/nasa-close-approaches?start_date=2049-03-07",
        headers={"X-Request-Id": "req-nasa-cache"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "cache"
    assert body["stale"] is False
    assert body["start_date"] == "2049-03-07"
    assert body["end_date"] == "2049-03-07"
    get_cache.assert_awaited_once_with(
        date(2049, 3, 7), date(2049, 3, 7), "req-nasa-cache"
    )
    fetch_nasa.assert_not_awaited()


def test_nasa_cache_miss_fetches_saves_and_supports_end_date(monkeypatch, client):
    get_cache = AsyncMock(return_value=None)
    fetch_nasa = AsyncMock(return_value=[NASA_ITEM_DICT])
    put_cache = AsyncMock(return_value=nasa_cache(end_date="2049-03-07"))
    monkeypatch.setattr("app.services.data_service_client.get_nasa_cache", get_cache)
    monkeypatch.setattr(
        "app.services.neo_adapter_client.fetch_nasa_close_approaches", fetch_nasa
    )
    monkeypatch.setattr("app.services.data_service_client.put_nasa_cache", put_cache)

    response = client.get(
        "/neos/nasa-close-approaches",
        params={"start_date": "2049-03-03", "end_date": "2049-03-07"},
        headers={"X-Request-Id": "req-nasa-miss"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "nasa-api"
    assert body["stale"] is False
    assert body["total"] == 1
    get_cache.assert_awaited_once_with(
        date(2049, 3, 3), date(2049, 3, 7), "req-nasa-miss"
    )
    fetch_nasa.assert_awaited_once_with(
        date(2049, 3, 3), date(2049, 3, 7), "req-nasa-miss"
    )
    put_cache.assert_awaited_once_with(
        date(2049, 3, 3),
        date(2049, 3, 7),
        [NASA_ITEM_DICT],
        "req-nasa-miss",
    )


def test_nasa_stale_cache_fallback_on_429(monkeypatch, client):
    monkeypatch.setattr(
        "app.services.data_service_client.get_nasa_cache",
        AsyncMock(return_value=nasa_cache(stale=True)),
    )
    monkeypatch.setattr(
        "app.services.neo_adapter_client.fetch_nasa_close_approaches",
        AsyncMock(side_effect=neo_adapter_client.RateLimitError(retry_after=180)),
    )

    response = client.get("/neos/nasa-close-approaches?start_date=2049-03-03")

    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "cache"
    assert body["stale"] is True
    assert body["retry_after"] == 180


def test_nasa_429_propagated_when_no_cache(monkeypatch, client):
    monkeypatch.setattr(
        "app.services.data_service_client.get_nasa_cache",
        AsyncMock(return_value=None),
    )
    monkeypatch.setattr(
        "app.services.neo_adapter_client.fetch_nasa_close_approaches",
        AsyncMock(side_effect=neo_adapter_client.RateLimitError(retry_after=90)),
    )

    response = client.get(
        "/neos/nasa-close-approaches?start_date=2049-03-03",
        headers={"X-Request-Id": "req-429"},
    )

    assert response.status_code == 429
    assert response.headers["Retry-After"] == "90"
    assert response.json()["error"] == {
        "code": "upstream_rate_limit_reached",
        "message": "Upstream rate limited, retry after 90s",
        "request_id": "req-429",
    }



@pytest.mark.parametrize("start_date", ["not-a-date", "18-47-79"])
def test_nasa_rejects_invalid_start_date(start_date, client):
    response = client.get(
        "/neos/nasa-close-approaches",
        params={"start_date": start_date},
    )

    assert response.status_code == 422


def test_nasa_requires_start_date(client):
    response = client.get("/neos/nasa-close-approaches")

    assert response.status_code == 422


def test_nasa_422_validation_propagated(monkeypatch, client):
    monkeypatch.setattr(
        "app.services.data_service_client.get_nasa_cache",
        AsyncMock(return_value=None),
    )
    monkeypatch.setattr(
        "app.services.neo_adapter_client.fetch_nasa_close_approaches",
        AsyncMock(
            side_effect=neo_adapter_client.UpstreamValidationError(
                status_code=422,
                error_code="validation_error",
                detail={
                    "error": {
                        "code": "validation_error",
                        "message": "end_date must be between start_date and 7 days after start_date",
                        "request_id": "adapter-request",
                    }
                },
            )
        ),
    )

    response = client.get(
        "/neos/nasa-close-approaches?start_date=2049-03-03&end_date=2049-03-20",
        headers={"X-Request-Id": "req-nasa-422"},
    )

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert body["error"]["request_id"] == "req-nasa-422"
    assert "end_date" in body["error"]["message"]
    assert body["error"]["detail"]["error"]["message"] == body["error"]["message"]