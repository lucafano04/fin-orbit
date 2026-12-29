"""The keys Telegram signs its id_tokens with come back gzipped about half the time, whatever the request asks for."""
import gzip
import json
import os
import threading
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import HTTPException

os.environ.setdefault("TELEGRAM_CLIENT_ID", "123456")
os.environ.setdefault("JWT_SECRET", "test-secret")

from app.core import security  # noqa: E402  (reads the two variables above when it is imported)

PRIVATE_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
JWKS = {"keys": [{**json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(PRIVATE_KEY.public_key())), "kid": "k1", "use": "sig", "alg": "RS256"}]}
PLAIN = json.dumps(JWKS).encode()
GZIPPED = (200, {"Content-Type": "application/json", "Content-Encoding": "gzip"}, gzip.compress(PLAIN))


def id_token() -> str:
    now = datetime.now(timezone.utc)
    claims = {"iss": security.TELEGRAM_ISSUER, "aud": security.TELEGRAM_CLIENT_ID, "sub": "42", "iat": now, "exp": now + timedelta(minutes=5)}
    return jwt.encode(claims, PRIVATE_KEY, algorithm="RS256", headers={"kid": "k1"})


class Keys(BaseHTTPRequestHandler):
    def do_GET(self):
        status, headers, body = self.server.answer
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


@pytest.fixture
def telegram_keys(monkeypatch):
    """A local stand-in for Telegram's key endpoint; set .answer to (status, headers, body)."""
    server = HTTPServer(("127.0.0.1", 0), Keys)
    server.answer = (200, {"Content-Type": "application/json"}, PLAIN)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    # a client of the class the service uses, with nothing cached yet, pointed at the stand-in
    monkeypatch.setattr(security, "jwks_client", type(security.jwks_client)(f"http://127.0.0.1:{server.server_port}/jwks.json"))
    yield server
    server.shutdown()


def test_plain_keys_verify_a_token(telegram_keys):
    assert security.verify_telegram_id_token(id_token())["sub"] == "42"


def test_gzipped_keys_verify_a_token(telegram_keys):
    telegram_keys.answer = GZIPPED
    assert security.verify_telegram_id_token(id_token())["sub"] == "42"


@pytest.mark.parametrize("answer", [(500, {}, b"oops"), (200, {}, b"<html>not keys</html>")])
def test_keys_that_cannot_be_read_are_a_502_not_a_500(telegram_keys, answer):
    telegram_keys.answer = answer
    with pytest.raises(HTTPException) as caught:
        security.verify_telegram_id_token(id_token())
    assert caught.value.status_code == 502


def test_keys_that_cannot_be_reached_are_a_502(telegram_keys):
    telegram_keys.shutdown()
    telegram_keys.server_close()
    with pytest.raises(HTTPException) as caught:
        security.verify_telegram_id_token(id_token())
    assert caught.value.status_code == 502
