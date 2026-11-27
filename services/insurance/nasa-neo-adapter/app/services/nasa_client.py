from datetime import date, datetime, timezone
from typing import Optional

import httpx

from app.core.config import NASA_API_KEY, NASA_FEED_URL, UPSTREAM_TIMEOUT_SECONDS
from app.schemas.neo import CloseApproachObject


class UpstreamError(Exception):
    pass


def _to_float(value) -> Optional[float]:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _parse_approach_datetime(approach: dict, fallback_date: str) -> datetime:
    epoch_ms = approach.get("epoch_date_close_approach")
    if isinstance(epoch_ms, (int, float)):
        return datetime.fromtimestamp(epoch_ms / 1000.0, tz=timezone.utc)
    return datetime.strptime(fallback_date, "%Y-%m-%d").replace(tzinfo=timezone.utc)


def parse_nasa_feed(payload: dict) -> list[CloseApproachObject]:
    neo_by_date = payload.get("near_earth_objects")
    if not isinstance(neo_by_date, dict):
        raise UpstreamError("Unexpected NASA NeoWs payload format")

    objects: list[CloseApproachObject] = []
    for day_str, day_items in neo_by_date.items():
        if not isinstance(day_items, list):
            continue
        for item in day_items:
            diam_m = item.get("estimated_diameter", {}).get("meters", {})
            approaches = item.get("close_approach_data") or []
            if not approaches:
                continue

            # Select just the first approach for now, even if there are multiple approaches on the same day.
            ca = approaches[0]
            objects.append(
                CloseApproachObject(
                    neo_id=str(item.get("id", "")),
                    name=str(item.get("name", "Unknown")),
                    is_potentially_hazardous=bool(
                        item.get("is_potentially_hazardous_asteroid", False)
                    ),
                    estimated_diameter_m_min=_to_float(diam_m.get("estimated_diameter_min")),
                    estimated_diameter_m_max=_to_float(diam_m.get("estimated_diameter_max")),
                    close_approach_at=_parse_approach_datetime(ca, day_str),
                    miss_distance_km=_to_float(ca.get("miss_distance", {}).get("kilometers")),
                    miss_distance_lunar=_to_float(ca.get("miss_distance", {}).get("lunar")),
                    relative_velocity_km_s=_to_float(
                        ca.get("relative_velocity", {}).get("kilometers_per_second") # same unit measurement as esa-neo-adapter data
                    ),
                    orbiting_body=str(ca.get("orbiting_body", "Earth")),
                )
            )

    objects.sort(key=lambda o: o.close_approach_at)
    return objects


async def fetch_close_approaches(
    start_date: date, end_date: date
) -> list[CloseApproachObject]:
    params = {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "api_key": NASA_API_KEY,
    }
    try:
        async with httpx.AsyncClient(timeout=UPSTREAM_TIMEOUT_SECONDS) as client:
            resp = await client.get(NASA_FEED_URL, params=params)
            resp.raise_for_status()
            data = resp.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise UpstreamError(f"NASA NeoWs unreachable or returned error: {exc}") from exc

    return parse_nasa_feed(data)