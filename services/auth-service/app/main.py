import os
from datetime import datetime, timedelta, timezone
from typing import Optional

import httpx
import jwt
from jwt import PyJWKClient
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

TELEGRAM_CLIENT_ID = os.environ["TELEGRAM_CLIENT_ID"]
JWT_SECRET = os.environ["JWT_SECRET"]
USER_DATA_SERVICE_URL = os.environ.get("USER_DATA_SERVICE_URL", "http://user-data-service:8002")

TELEGRAM_ISSUER = "https://oauth.telegram.org"
TELEGRAM_JWKS_URL = "https://oauth.telegram.org/.well-known/jwks.json"

JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = 24

app = FastAPI(title="Fin Orbit - Auth Service", version="0.1.0")
bearer_scheme = HTTPBearer()
jwks_client = PyJWKClient(TELEGRAM_JWKS_URL)


from uuid import UUID

# --- Modelli di risposta e di errore ---
class UserResponse(BaseModel):
    id: UUID
    display_name: str
    username: Optional[str] = None
    avatar_url: Optional[str] = None
    created_at: datetime

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "display_name": "Samantha Cristoforetti",
                "username": "ESAsamanthaCristoforetti",
                "avatar_url": "https://t.me/i/userpic/320/example.jpg",
                "created_at": "2026-11-22T18:30:00Z",
            }
        }
    }


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class ErrorResponse(BaseModel):
    detail: str

class TelegramAuthPayload(BaseModel):
    id_token: str = Field(
        ...,
        min_length=10,
        description="OIDC ID Token (JWT) signed by Telegram and returned by the Telegram Login Widget.",
        examples=[
            "eyJhbGciOiJSUzI1NiIsImtpZCI6ImFiYzEyMyJ9.eyJzdWIiOiI0MDExNTk5NDE3NDY2OTUwODIyIiwiYXVkIjoiMTcxMDk5NjE4NyIsImlzcyI6Imh0dHBzOi8vb2F1dGgudGVsZWdyYW0ub3JnIn0.signature"
        ],
    )

def verify_telegram_id_token(id_token: str) -> dict:
    try:
        signing_key = jwks_client.get_signing_key_from_jwt(id_token)
        claims = jwt.decode(
            id_token,
            signing_key.key,
            algorithms=["RS256"],
            audience=TELEGRAM_CLIENT_ID,
            issuer=TELEGRAM_ISSUER,
        )
        return claims
    except jwt.PyJWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid Telegram id_token: {e}")


def create_jwt(user: dict) -> str:
    now = datetime.now(timezone.utc)
    claims = {
        "iss": "fin-orbit-auth",
        "aud": "fin-orbit",
        "sub": user["id"],
        "display_name": user["display_name"],
        "iat": now,
        "exp": now + timedelta(hours=JWT_EXPIRE_HOURS),
    }
    return jwt.encode(claims, JWT_SECRET, algorithm=JWT_ALGORITHM)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post(
        "/telegram",
        response_model=TokenResponse,
        responses={
            401: {"model": ErrorResponse, "description": "Invalid or expired Telegram id_token"},
            502: {"model": ErrorResponse, "description": "user-data-service unreachable or error"},
        },
)
async def login_telegram(payload: TelegramAuthPayload):
    claims = verify_telegram_id_token(payload.id_token)

    display_name = claims.get("name") or claims.get("given_name") or claims.get("preferred_username") or "Telegram User"
    provider_user_id = str(claims["sub"])

    # Chiama user-data-service (Data Layer) via REST interno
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


@app.get(
    "/me",
    response_model=UserResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Missing, invalid, or expired Bearer token"},
        404: {"model": ErrorResponse, "description": "User not found"},
    },
)
async def get_me(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    token = credentials.credentials
    try:
        claims = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{USER_DATA_SERVICE_URL}/users/{claims['sub']}", timeout=5.0)
        if resp.status_code != 200:
            raise HTTPException(status_code=404, detail="User not found")
        return resp.json()