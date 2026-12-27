"""HTTP client for auth-service /me.

Insurance-pcs delegates token validation entirely to auth-service:
it forwards the Bearer token as-is and uses the returned user id.
No local JWT decoding inside insurance-pcs.
"""
from __future__ import annotations

import httpx2

from app.core.config import settings

_ME_PATH = "/me"


class AuthServiceAuthError(Exception):
    """Raised when auth-service returns 401 — propagate as 401 to the client."""


class AuthServiceUnavailableError(Exception):
    """Raised on network / 5xx errors — propagate as 503."""


async def get_current_user(token: str, request_id: str | None = None) -> dict:
    """
    Call GET /me on auth-service with the caller's Bearer token.

    Returns the user dict (contains at least 'id' / 'user_id').
    Raises:
      AuthServiceAuthError        — 401 from auth-service (bad/expired token)
      AuthServiceUnavailableError — network error or 5xx
    """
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
