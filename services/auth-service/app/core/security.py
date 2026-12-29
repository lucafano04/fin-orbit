from datetime import datetime, timedelta, timezone

import httpx2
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


class TelegramJWKClient(PyJWKClient):
    """PyJWKClient that can read Telegram's answer.

    Telegram's JWKS endpoint gzips its body about half the time, whatever the request says (an "Accept-Encoding:
    identity" header does not stop it), and PyJWKClient reads the raw bytes: json.load failed with a UnicodeDecodeError
    and the login answered 500. httpx2 unzips the body; anything it cannot read is a PyJWKClientConnectionError, which
    verify_telegram_id_token turns into a 502.
    """

    def fetch_data(self):
        try:
            response = httpx2.get(self.uri, timeout=self.timeout)
            response.raise_for_status()
            jwk_set = response.json()
        except (httpx2.HTTPError, ValueError) as e:
            raise jwt.PyJWKClientConnectionError(f'Fail to fetch data from the url, err: "{e}"') from e
        if self.jwk_set_cache is not None:
            self.jwk_set_cache.put(jwk_set)
        return jwk_set


jwks_client = TelegramJWKClient(TELEGRAM_JWKS_URL)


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