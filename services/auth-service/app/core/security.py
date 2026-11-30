from datetime import datetime, timedelta, timezone

import jwt
from fastapi import HTTPException
from fastapi.security import HTTPBearer
from jwt import PyJWKClient

from app.core.config import (
    JWT_ALGORITHM,
    JWT_AUDIENCE,
    JWT_EXPIRE_HOURS,
    JWT_ISSUER,
    JWT_SECRET,
    TELEGRAM_CLIENT_ID,
    TELEGRAM_ISSUER,
    TELEGRAM_JWKS_URL,
)

bearer_scheme = HTTPBearer()

# PyJWKClient uses urllib internally. Telegram's JWKS endpoint returns gzip-
# compressed bodies even when the client doesn't advertise gzip support, and
# PyJWKClient doesn't decompress — causing a UnicodeDecodeError on json.load.
# Setting "Accept-Encoding: identity" tells the server not to compress.
jwks_client = PyJWKClient(
    TELEGRAM_JWKS_URL,
    headers={"Accept-Encoding": "identity"},
)


def verify_telegram_id_token(id_token: str) -> dict:
    try:
        signing_key = jwks_client.get_signing_key_from_jwt(id_token)
        return jwt.decode(
            id_token,
            signing_key.key,
            algorithms=["RS256"],
            audience=TELEGRAM_CLIENT_ID,
            issuer=TELEGRAM_ISSUER,
        )
    except jwt.PyJWKClientConnectionError as e:
        raise HTTPException(status_code=502, detail=f"Unable to verify Telegram id_token: {e}")
    except jwt.PyJWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid Telegram id_token: {e}")


def create_jwt(user: dict) -> str:
    now = datetime.now(timezone.utc)
    claims = {
        "iss": JWT_ISSUER,
        "aud": JWT_AUDIENCE,
        "sub": user["id"],
        "display_name": user["display_name"],
        "username": user.get("username"),
        "iat": now,
        "exp": now + timedelta(hours=JWT_EXPIRE_HOURS),
    }
    return jwt.encode(claims, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_jwt(token: str) -> dict:
    try:
        return jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
            audience=JWT_AUDIENCE,
            issuer=JWT_ISSUER,
        )
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")