from datetime import date
from typing import Any

import httpx2 as httpx

from app.core.config import settings


class DataServiceError(Exception):
    pass


async def get_esa_cache(request_id: str) -> dict[str, Any] | None:
    async with httpx.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.get(
                f"{settings.data_service_url}/cache/esa-risk",
                headers={"X-Request-Id": request_id},
            )
        except httpx.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code == 404:
        return None
    if resp.status_code >= 400:
        raise DataServiceError(f"Data service error ({resp.status_code})")
    return resp.json()


async def put_esa_cache(
    items: list[dict[str, Any]], request_id: str
) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.put(
                f"{settings.data_service_url}/cache/esa-risk",
                json={"items": items, "ttl_hours": settings.cache_ttl_hours},
                headers={"X-Request-Id": request_id},
            )
        except httpx.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code >= 400:
        raise DataServiceError(f"Failed to save ESA cache ({resp.status_code})")
    return resp.json()


async def get_nasa_cache(
    start_date: date, end_date: date, request_id: str
) -> dict[str, Any] | None:
    async with httpx.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.get(
                f"{settings.data_service_url}/cache/nasa-feed",
                params={
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                },
                headers={"X-Request-Id": request_id},
            )
        except httpx.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code == 404:
        return None
    if resp.status_code >= 400:
        raise DataServiceError(f"Data service error ({resp.status_code})")
    return resp.json()


async def put_nasa_cache(
    start_date: date,
    end_date: date,
    items: list[dict[str, Any]],
    request_id: str,
) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.put(
                f"{settings.data_service_url}/cache/nasa-feed",
                json={
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "items": items,
                    "ttl_hours": settings.cache_ttl_hours,
                },
                headers={"X-Request-Id": request_id},
            )
        except httpx.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code >= 400:
        raise DataServiceError(f"Failed to save NASA cache ({resp.status_code})")
    return resp.json()