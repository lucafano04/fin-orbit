from datetime import date
from typing import Any

import httpx2

from app.core.config import settings
from app.schemas.policy import PolicyCreate
from app.schemas.quote import QuoteCreate, QuoteResponse

class DataServiceError(Exception):
    pass


class DataServiceValidationError(Exception):
    def __init__(self, status_code: int, detail: Any, error_code: str = "validation_error"):
        self.status_code = status_code
        self.detail = detail
        self.error_code = error_code
        super().__init__(str(detail))


def _raise_validation_or_error(resp: httpx2.Response, operation: str) -> None:
    if resp.status_code in (400, 404, 409, 422):
        data = resp.json()
        err = data.get("error") if isinstance(data, dict) else None
        if isinstance(err, dict):
            raise DataServiceValidationError(
                status_code=resp.status_code,
                detail=err.get("message", data),
                error_code=err.get("code", "validation_error"),
            )
        raise DataServiceValidationError(
            status_code=resp.status_code,
            detail=data.get("detail", data),
            error_code=data.get("error_code", "validation_error"),
        )
    if resp.status_code >= 400:
        raise DataServiceError(f"{operation} ({resp.status_code})")


async def get_esa_cache(
    request_id: str,
    designations: list[str] | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    limit: int | None = None,
    offset: int = 0,
) -> dict[str, Any] | None:
    params = {}
    if designations:
        params["designations"] = designations
    print(f"Fetching ESA cache with request_id={request_id}, designations={designations}, start_date={start_date}, end_date={end_date}")
    if start_date:
        params["start_date"] = start_date.isoformat()
    if end_date:
        params["end_date"] = end_date.isoformat()
    if limit is not None:
        params["limit"] = limit
    if offset:
        params["offset"] = offset
    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.get(
                f"{settings.data_service_url}/cache/esa-risk",
                params=params,
                headers={"X-Request-Id": request_id},
            )
        except httpx2.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code == 404:
        return None
    _raise_validation_or_error(resp, "Data service error")
    return resp.json()


async def put_esa_cache(
    items: list[dict[str, Any]], request_id: str
) -> dict[str, Any]:
    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.put(
                f"{settings.data_service_url}/cache/esa-risk",
                json={"items": items, "ttl_hours": settings.cache_ttl_hours},
                headers={"X-Request-Id": request_id},
            )
        except httpx2.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code >= 400:
        _raise_validation_or_error(resp, "Failed to save ESA cache")
    return resp.json()


async def get_nasa_cache(
    start_date: date, end_date: date, request_id: str
) -> dict[str, Any] | None:
    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.get(
                f"{settings.data_service_url}/cache/nasa-feed",
                params={
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                },
                headers={"X-Request-Id": request_id},
            )
        except httpx2.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code == 404:
        return None
    _raise_validation_or_error(resp, "Data service error")
    return resp.json()


async def put_nasa_cache(
    start_date: date,
    end_date: date,
    items: list[dict[str, Any]],
    request_id: str,
) -> dict[str, Any]:
    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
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
        except httpx2.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code >= 400:
        _raise_validation_or_error(resp, "Failed to save NASA cache")
    return resp.json()


#  --------------  Handle the save of ESA/RANGE quote results to the data service cache  --------------
async def save_quote(body: QuoteCreate, request_id: str) -> QuoteResponse:
    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.post(
                f"{settings.data_service_url}/quotes",
                json=body.model_dump(mode="json"),
                headers={"X-Request-Id": request_id},
            )
        except httpx2.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code >= 400:
        _raise_validation_or_error(resp, "Failed to save quote")
    return resp.json()


async def get_quote(
    quote_id: str,
    request_id: str,
    user_id: str | None = None,
) -> dict[str, Any] | None:
    headers: dict[str, str] = {"X-Request-Id": request_id}
    if user_id:
        headers["X-User-Id"] = user_id

    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.get(
                f"{settings.data_service_url}/quotes/{quote_id}",
                headers=headers,
            )
        except httpx2.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code == 404:
        return None
    if resp.status_code >= 400:
        _raise_validation_or_error(resp, "Failed to fetch quote")
    return resp.json()


async def list_quotes(
    user_id: str,
    request_id: str,
) -> list[dict[str, Any]]:
    headers: dict[str, str] = {
        "X-Request-Id": request_id,
        "X-User-Id": user_id,
    }

    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.get(
                f"{settings.data_service_url}/quotes",
                params={"user_id": user_id},
                headers=headers,
            )
        except httpx2.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code >= 400:
        _raise_validation_or_error(resp, "Failed to list quotes")
    return resp.json()


async def create_policy(
    body: PolicyCreate,
    request_id: str,
    user_id: str,
) -> dict[str, Any]:
    headers: dict[str, str] = {
        "X-Request-Id": request_id,
        "X-User-Id": user_id,
    }

    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.post(
                f"{settings.data_service_url}/policies",
                json=body.model_dump(mode="json"),
                headers=headers,
            )
        except httpx2.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code >= 400:
        _raise_validation_or_error(resp, "Failed to create policy")
    return resp.json()


async def list_policies(
    user_id: str,
    request_id: str,
) -> list[dict[str, Any]]:
    headers: dict[str, str] = {
        "X-Request-Id": request_id,
        "X-User-Id": user_id,
    }

    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.get(
                f"{settings.data_service_url}/policies",
                params={"user_id": user_id},
                headers=headers,
            )
        except httpx2.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code >= 400:
        _raise_validation_or_error(resp, "Failed to list policies")
    return resp.json()


async def get_policy(
    policy_id: str,
    request_id: str,
    user_id: str,
) -> dict[str, Any] | None:
    headers: dict[str, str] = {
        "X-Request-Id": request_id,
        "X-User-Id": user_id,
    }

    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.get(
                f"{settings.data_service_url}/policies/{policy_id}",
                headers=headers,
            )
        except httpx2.HTTPError as exc:
            raise DataServiceError(f"Data service unreachable: {exc}") from exc

    if resp.status_code == 404:
        return None
    if resp.status_code >= 400:
        _raise_validation_or_error(resp, "Failed to fetch policy")
    return resp.json()