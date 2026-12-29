import os

TELEGRAM_CLIENT_ID = os.environ["TELEGRAM_CLIENT_ID"]
JWT_SECRET = os.environ["JWT_SECRET"]
USER_DATA_SERVICE_URL = os.environ.get("USER_DATA_SERVICE_URL", "http://user-data-service:8002")

TELEGRAM_ISSUER = "https://oauth.telegram.org"
TELEGRAM_JWKS_URL = "https://oauth.telegram.org/.well-known/jwks.json"

JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = 24
JWT_ISSUER = "fin-orbit-auth"
JWT_AUDIENCE = "fin-orbit"