from datetime import date, datetime, timezone
from typing import Optional
import logging
import time

import httpx2 as httpx

from app.core.config import NASA_API_KEY, NASA_FEED_URL, UPSTREAM_TIMEOUT_SECONDS
from app.schemas.neo import CloseApproachObject

logger = logging.getLogger(__name__)
_blocked_until: float = 0.0
DEFAULT_COOLDOWN_SECONDS = 60

rate_limit_status: dict[str, int | None] = {
    "limit": None,
    "remaining": None,
}

class UpstreamError(Exception):
    pass

class RateLimitError(Exception):
    def __init__(self, retry_after: int):
        self.retry_after = retry_after
        super().__init__(f"NASA API rate limit reached. Retry after {retry_after}s.")


def _check_rate_limit_block() -> None:
    remaining = int(_blocked_until - time.monotonic())
    if remaining > 0:
        raise RateLimitError(retry_after=remaining)


def _update_rate_limit_state(resp) -> None:
    global _blocked_until

    limit_hdr = resp.headers.get("X-RateLimit-Limit")
    remaining_hdr = resp.headers.get("X-RateLimit-Remaining")

    if limit_hdr and limit_hdr.isdigit():
        rate_limit_status["limit"] = int(limit_hdr)
    if remaining_hdr and remaining_hdr.isdigit():
        rate_limit_status["remaining"] = int(remaining_hdr)

    if resp.status_code == 429:
        retry_after = int(resp.headers.get("Retry-After", DEFAULT_COOLDOWN_SECONDS))
        _blocked_until = time.monotonic() + retry_after
        logger.warning("NASA API returned 429. Cooling down for %ds.", retry_after)
        raise RateLimitError(retry_after=retry_after)

    rem = rate_limit_status["remaining"]
    if rem is not None and rem < 50:
        logger.warning(
            "NASA API rate limit low: %d/%s remaining (rolling 1h window). Timestamp: %s",
            rem,
            rate_limit_status["limit"],
            datetime.now(timezone.utc),
        )


def get_rate_limit_status() -> dict[str, int | None]:
    return {
        "limit": rate_limit_status["limit"],
        "remaining": rate_limit_status["remaining"],
        "blocked_for_seconds": max(0, int(_blocked_until - time.monotonic())),
    }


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
        _check_rate_limit_block()
        async with httpx.AsyncClient(timeout=UPSTREAM_TIMEOUT_SECONDS) as client:
            resp = await client.get(NASA_FEED_URL, params=params)
            _update_rate_limit_state(resp)
            resp.raise_for_status()
            data = resp.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise UpstreamError(f"NASA NeoWs unreachable or returned error: {exc}") from exc

    return parse_nasa_feed(data)