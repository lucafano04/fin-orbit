import httpx2 as httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.core.config import USER_DATA_SERVICE_URL
from app.core.security import bearer_scheme, create_jwt, decode_jwt, verify_telegram_id_token
from app.schemas.auth import ErrorResponse, TelegramAuthPayload, TokenResponse, UserResponse

router = APIRouter(tags=["Auth"])


@router.post(
    "/telegram",
    response_model=TokenResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid or expired Telegram id_token"},
        502: {"model": ErrorResponse, "description": "user-data-service unreachable or error"},
    },
)
async def login_telegram(payload: TelegramAuthPayload):
    claims = verify_telegram_id_token(payload.id_token)

    display_name = (
        claims.get("name")
        or claims.get("given_name")
        or claims.get("preferred_username")
        or "Telegram User"
    )
    provider_user_id = str(claims["sub"])

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{USER_DATA_SERVICE_URL}/users/find-or-create",
            json={
                "provider": "telegram",
                "provider_user_id": provider_user_id,
                "username": claims.get("preferred_username"),
                "display_name": display_name,
                "avatar_url": claims.get("picture"),
            },
            timeout=5.0,
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=502, detail="user-data-service error")
        user = resp.json()

    token = create_jwt(user)
    return {"access_token": token, "token_type": "bearer", "user": user}


@router.get(
    "/me",
    response_model=UserResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Missing, invalid, or expired Bearer token"},
        404: {"model": ErrorResponse, "description": "User not found"},
    },
)
async def get_me(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    claims = decode_jwt(credentials.credentials)

    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{USER_DATA_SERVICE_URL}/users/{claims['sub']}", timeout=5.0)
        if resp.status_code != 200:
            raise HTTPException(status_code=404, detail="User not found")
        return resp.json()