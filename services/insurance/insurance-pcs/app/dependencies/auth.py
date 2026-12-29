"""User id of the caller, asked to auth-service.

auto_error=False because quotes can also be requested without login.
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
    """User id, or None without a token."""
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
    """Same as above but the login is required."""
    if user_id is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user_id
