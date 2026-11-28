from datetime import date
from typing import Any

import httpx2 as httpx
from app.core.config import settings


class UpstreamError(Exception):
    pass


class RateLimitError(Exception):
    def __init__(self, retry_after: int):
        self.retry_after = retry_after
        super().__init__(f"Upstream rate limited, retry after {retry_after}s")


async def fetch_esa_risk_list(request_id: str) -> list[dict[str, Any]]:
    async with httpx.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.get(
                f"{settings.esa_adapter_url}/risk-list",
                headers={"X-Request-Id": request_id},
            )
        except httpx.HTTPError as exc:
            raise UpstreamError(f"ESA adapter unreachable: {exc}") from exc

    if resp.status_code >= 400:
        raise UpstreamError(f"ESA adapter error ({resp.status_code})")
    return resp.json().get("items", [])


async def fetch_nasa_close_approaches(
    start_date: date, end_date: date, request_id: str
) -> list[dict[str, Any]]:
    async with httpx.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.get(
                f"{settings.nasa_adapter_url}/close-approaches",
                params={
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                },
                headers={"X-Request-Id": request_id},
            )
        except httpx.HTTPError as exc:
            raise UpstreamError(f"NASA adapter unreachable: {exc}") from exc

    if resp.status_code == 429:
        retry_after = int(resp.headers.get("Retry-After", "60"))
        raise RateLimitError(retry_after=retry_after)
    if resp.status_code >= 400:
        raise UpstreamError(f"NASA adapter error ({resp.status_code})")
    return resp.json().get("items", [])