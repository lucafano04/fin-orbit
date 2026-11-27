import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import nasa_client

client = TestClient(app)

SAMPLE_NASA_PAYLOAD = {
    "element_count": 2,
    "near_earth_objects": {
        "2026-11-24": [
            {
                "id": "3542519",
                "name": "(2010 PK9)",
                "is_potentially_hazardous_asteroid": True,
                "estimated_diameter": {
                    "meters": {
                        "estimated_diameter_min": 110.8,
                        "estimated_diameter_max": 247.7,
                    }
                },
                "close_approach_data": [
                    {
                        "epoch_date_close_approach": 1795530120000,
                        "relative_velocity": {"kilometers_per_second": "15.09"},
                        "miss_distance": {
                            "kilometers": "4120500.5",
                            "lunar": "10.719",
                        },
                        "orbiting_body": "Earth",
                    }
                ],
            }
        ]
    },
}


@pytest.fixture(autouse=True)
def reset_rate_limit_state():
    """Reset the rate limit state before each test to avoid interference between tests."""
    nasa_client._blocked_until = 0.0
    nasa_client.rate_limit_status["limit"] = None
    nasa_client.rate_limit_status["remaining"] = None


def test_parse_nasa_feed():
    objects = nasa_client.parse_nasa_feed(SAMPLE_NASA_PAYLOAD)

    assert len(objects) == 1
    obj = objects[0]
    assert obj.neo_id == "3542519"
    assert obj.name == "(2010 PK9)"
    assert obj.is_potentially_hazardous is True
    assert obj.estimated_diameter_m_min == 110.8
    assert obj.miss_distance_km == 4120500.5
    assert obj.orbiting_body == "Earth"


def test_get_close_approaches_mocked(monkeypatch):
    async def fake_fetch(start_date, end_date):
        return nasa_client.parse_nasa_feed(SAMPLE_NASA_PAYLOAD)

    monkeypatch.setattr(
        "app.routers.close_approaches.fetch_close_approaches", fake_fetch
    )

    resp = client.get("/close-approaches?start_date=2026-11-24")
    assert resp.status_code == 200
    body = resp.json()
    assert body["start_date"] == "2026-11-24"
    assert body["end_date"] == "2026-11-24"
    assert body["total"] == 1
    assert body["items"][0]["neo_id"] == "3542519"
    assert body["items"][0]["name"] == "(2010 PK9)"
    assert body["items"][0]["is_potentially_hazardous"] is True
    assert body["items"][0]["estimated_diameter_m_min"] == 110.8
    assert body["items"][0]["miss_distance_km"] == 4120500.5
    assert body["items"][0]["orbiting_body"] == "Earth"
    assert "as_of" in body


def test_get_close_approaches_invalid_range():
    resp = client.get(
        "/close-approaches?start_date=2026-11-01&end_date=2026-11-15",
        headers={"X-Request-Id": "req-422"},
    )
    assert resp.status_code == 422
    assert resp.json()["error"]["code"] == "validation_error"
    assert resp.json()["error"]["request_id"] == "req-422"


def test_get_close_approaches_upstream_error(monkeypatch):
    async def fake_fetch_fail(start_date, end_date):
        raise nasa_client.UpstreamError("NASA down")

    monkeypatch.setattr(
        "app.routers.close_approaches.fetch_close_approaches", fake_fetch_fail
    )

    resp = client.get(
        "/close-approaches?start_date=2026-11-24",
        headers={"X-Request-Id": "req-502"},
    )
    assert resp.status_code == 502
    assert resp.json()["error"]["code"] == "upstream_error"
    assert resp.json()["error"]["request_id"] == "req-502"


def test_get_close_approaches_rate_limited(monkeypatch):
    async def fake_fetch_rate_limited(start_date, end_date):
        raise nasa_client.RateLimitError(retry_after=120)

    monkeypatch.setattr(
        "app.routers.close_approaches.fetch_close_approaches",
        fake_fetch_rate_limited,
    )

    resp = client.get(
        "/close-approaches?start_date=2026-11-24",
        headers={"X-Request-Id": "req-429"},
    )
    assert resp.status_code == 429
    assert resp.headers["Retry-After"] == "120"
    assert resp.json()["error"]["code"] == "upstream_rate_limit_reached"
    assert resp.json()["error"]["request_id"] == "req-429"


def test_rate_limit_update_and_fail_fast():
    class Fake429Response:
        status_code = 429
        headers = {
            "X-RateLimit-Limit": "1000",
            "X-RateLimit-Remaining": "0",
            "Retry-After": "300",
        }
    # Test that the rate limit state is updated correctly and that subsequent calls raise RateLimitError
    with pytest.raises(nasa_client.RateLimitError) as exc_info:
        nasa_client._update_rate_limit_state(Fake429Response())
    assert exc_info.value.retry_after == 300

    # Test that subsequent calls to _check_rate_limit_block raise RateLimitError
    with pytest.raises(nasa_client.RateLimitError) as block_exc:
        nasa_client._check_rate_limit_block()
    assert 0 < block_exc.value.retry_after <= 300

    # Test that the rate limit status endpoint reflects the updated state
    resp = client.get("/rate-limit-status")
    assert resp.status_code == 200
    body = resp.json()
    assert body["limit"] == 1000
    assert body["remaining"] == 0
    assert 0 < body["blocked_for_seconds"] <= 300


def test_get_rate_limit_initial_state():
    resp = client.get("/rate-limit-status")
    assert resp.status_code == 200
    assert resp.json() == {
        "limit": None,
        "remaining": None,
        "blocked_for_seconds": 0,
    }