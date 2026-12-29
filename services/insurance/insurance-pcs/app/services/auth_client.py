"""Client for auth-service: the token is checked there, not here."""
from __future__ import annotations

import httpx2

from app.core.config import settings

_ME_PATH = "/me"


class AuthServiceAuthError(Exception):
    """Token not valid, 401 to the client."""


class AuthServiceUnavailableError(Exception):
    """auth-service does not answer, 503 to the client."""


async def get_current_user(token: str, request_id: str | None = None) -> dict:
    """Returns the user that owns the token."""
    headers: dict[str, str] = {"Authorization": f"Bearer {token}"}
    if request_id:
        headers["X-Request-Id"] = request_id

    try:
        async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
            resp = await client.get(
                f"{settings.auth_service_url}{_ME_PATH}",
                headers=headers,
            )
    except httpx2.HTTPError as exc:
        raise AuthServiceUnavailableError(f"auth-service unreachable: {exc}") from exc

    if resp.status_code == 401:
        raise AuthServiceAuthError("Invalid or expired token")
    if resp.status_code >= 500:
        raise AuthServiceUnavailableError(f"auth-service error ({resp.status_code})")
    if resp.status_code >= 400:
        raise AuthServiceUnavailableError(f"auth-service unexpected response ({resp.status_code})")

    return resp.json()
