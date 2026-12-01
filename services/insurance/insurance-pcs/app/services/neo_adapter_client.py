from datetime import date
from typing import Any

import httpx2
from app.core.config import settings


class UpstreamError(Exception):
    pass


class RateLimitError(Exception):
    def __init__(self, retry_after: int):
        self.retry_after = retry_after
        super().__init__(f"Upstream rate limited, retry after {retry_after}s")


class UpstreamValidationError(Exception):
    def __init__(self, status_code: int, error_code: str, detail: Any):
        self.status_code = status_code
        self.error_code = error_code
        self.detail = detail
        super().__init__(str(detail))


async def fetch_esa_risk_list(request_id: str) -> list[dict[str, Any]]:
    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.get(
                f"{settings.esa_adapter_url}/risk-list",
                headers={"X-Request-Id": request_id},
            )
        except httpx2.HTTPError as exc:
            raise UpstreamError(f"ESA adapter unreachable: {exc}") from exc

    if resp.status_code in (400, 422):
        data = resp.json()
        nested_error = data.get("error", {}) if isinstance(data, dict) else {}
        raise UpstreamValidationError(
            status_code=resp.status_code,
            error_code=nested_error.get("code", "validation_error"),
            detail=data,
        )
    if resp.status_code >= 400:
        raise UpstreamError(f"ESA adapter error ({resp.status_code})")
    return resp.json().get("items", [])


async def fetch_nasa_close_approaches(
    start_date: date, end_date: date, request_id: str
) -> list[dict[str, Any]]:
    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.get(
                f"{settings.nasa_adapter_url}/close-approaches",
                params={
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                },
                headers={"X-Request-Id": request_id},
            )
        except httpx2.HTTPError as exc:
            raise UpstreamError(f"NASA adapter unreachable: {exc}") from exc

    if resp.status_code == 429:
        retry_after = int(resp.headers.get("Retry-After", "60"))
        raise RateLimitError(retry_after=retry_after)
    if resp.status_code in (400, 422):
        data = resp.json()
        nested_error = data.get("error", {}) if isinstance(data, dict) else {}
        raise UpstreamValidationError(
            status_code=resp.status_code,
            error_code=nested_error.get("code", "validation_error"),
            detail=data,
        )
    if resp.status_code >= 400:
        raise UpstreamError(f"NASA adapter error ({resp.status_code})")
    return resp.json().get("items", [])