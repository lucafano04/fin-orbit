"""FastAPI dependency — extract and optionally validate the caller's identity.

Delegates token validation entirely to auth-service /me:
no local JWT decoding inside insurance-pcs.

Using HTTPBearer(auto_error=False) so:
- Swagger UI shows the "Authorize" button automatically.
- Requests without an Authorization header are allowed (returns None for anonymous quotes).
- Requests with an invalid/expired Bearer token still return 401.
"""
from __future__ import annotations

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.services.auth_client import (
    AuthServiceAuthError,
    AuthServiceUnavailableError,
    get_current_user,
)

_bearer = HTTPBearer(auto_error=False)


async def get_current_user_id(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> str | None:
    """
    Dependency that returns the internal user_id (UUID string), or None if unauthenticated.

    Raises:
      401 — invalid/expired token (forwarded from auth-service)
      503 — auth-service unreachable
    """
    if credentials is None:
        return None

    token = credentials.credentials
    request_id: str | None = request.headers.get("X-Request-Id")

    try:
        data = await get_current_user(token, request_id=request_id)
    except AuthServiceAuthError as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    except AuthServiceUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    user_id = str(data.get("user_id") or data.get("id") or "")
    if not user_id:
        raise HTTPException(status_code=503, detail="auth-service returned no user_id")
    return user_id


async def require_current_user_id(
    user_id: str | None = Depends(get_current_user_id),
) -> str:
    """
    Dependency that requires an authenticated caller (returns user_id or raises 401).
    """
    if user_id is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user_id
