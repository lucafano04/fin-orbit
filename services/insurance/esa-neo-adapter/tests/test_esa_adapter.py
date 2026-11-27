from fastapi.testclient import TestClient

from app.main import app
from app.services import esa_client

client = TestClient(app)

SAMPLE_ESA_TEXT = """Last Update: 2026-03-05 17:37 UTC
           Object             |    Diameter    |             VI Max                                   |          VIs                  |
Num/des.           Name       |   m  |   *=Y   |      Date/Time   |  IP max  | PS max |TS  | Vel km/s | Years     | IP cum   | PS cum |
AAAAAAAAAAAA AAAAAAAAAAAAAAAA | NNNN |    A    | YYYY-MM-DD HH:MM | EEEEEEEE | NNN.NN | NN |  NNN.NN  | YYYY-YYYY | EEEEEEEE | NNN.NN |
2023VD3                       |   14 |    *    | 2034-11-08 17:08 |  2.35E-3 |  -2.67 |  0 |   21.01  | 2034-2039 |  2.35E-3 |  -2.67 |
101955                  Bennu |  484 |         | 2182-09-24 20:24 |  3.70E-4 |  -1.59 | NaN|   12.68  | 2178-2290 |  3.70E-4 |  -1.59 |
"""


def test_parse_esa_risk_list():
    as_of, objects = esa_client.parse_esa_risk_list(SAMPLE_ESA_TEXT)

    assert as_of.year == 2026
    assert as_of.month == 3
    assert as_of.day == 5
    assert as_of.hour == 17
    assert as_of.minute == 37
    assert len(objects) == 2
    assert objects[0].designation == "2023VD3"
    assert objects[0].name is None
    assert objects[0].diameter_m == 14.0
    assert objects[0].diameter_estimated is True
    assert objects[0].vi_max_at.year == 2034
    assert objects[0].vi_max_at.month == 11
    assert objects[0].vi_max_at.day == 8
    assert objects[0].vi_max_at.hour == 17
    assert objects[0].vi_max_at.minute == 8
    assert objects[0].impact_probability_max == 0.00235
    assert objects[0].palermo_scale_max == -2.67
    assert objects[0].torino_scale == 0
    assert objects[0].velocity_km_s == 21.01
    assert objects[0].years_range == "2034-2039"
    assert objects[0].impact_probability_cum == 0.00235
    assert objects[0].palermo_scale_cum == -2.67

    # Check composed name and NaN -> None handling
    assert objects[1].designation == "101955"
    assert objects[1].name == "Bennu"
    assert objects[1].diameter_m == 484.0
    assert objects[1].diameter_estimated is False
    assert objects[1].vi_max_at.year == 2182
    assert objects[1].vi_max_at.month == 9
    assert objects[1].vi_max_at.day == 24
    assert objects[1].vi_max_at.hour == 20
    assert objects[1].vi_max_at.minute == 24
    assert objects[1].impact_probability_max == 0.00037
    assert objects[1].palermo_scale_max == -1.59
    assert objects[1].torino_scale is None
    assert objects[1].velocity_km_s == 12.68
    assert objects[1].years_range == "2178-2290"
    assert objects[1].impact_probability_cum == 0.00037
    assert objects[1].palermo_scale_cum == -1.59


def test_get_risk_list_endpoint_mocked(monkeypatch):
    async def fake_fetch():
        return esa_client.parse_esa_risk_list(SAMPLE_ESA_TEXT)

    # Sostituisce la vera chiamata HTTP a ESA con quella finta
    monkeypatch.setattr("app.routers.risk_list.fetch_esa_risk_list", fake_fetch)

    resp = client.get("/risk-list?limit=1")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 2
    assert len(body["items"]) == 1
    assert body["items"][0]["designation"] == "2023VD3"


def test_get_risk_list_upstream_error(monkeypatch):
    async def fake_fetch_fail():
        raise esa_client.UpstreamError("ESA down")

    monkeypatch.setattr("app.routers.risk_list.fetch_esa_risk_list", fake_fetch_fail)

    resp = client.get("/risk-list", headers={"X-Request-Id": "test-req-123"})
    assert resp.status_code == 502
    assert resp.json()["error"]["code"] == "upstream_error"
    assert resp.json()["error"]["request_id"] == "test-req-123"