import os
from uuid import UUID
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg
from psycopg.rows import dict_row

DATABASE_URL = os.environ["DATABASE_URL"]

app = FastAPI(title="Fin Orbit - User Data Service", version="0.1.0")


# --- Modelli Pydantic (contratto JSON) ---
class FindOrCreateUserRequest(BaseModel):
    provider: str
    provider_user_id: str
    display_name: str
    username: Optional[str] = None
    avatar_url: Optional[str] = None


class UserResponse(BaseModel):
    id: UUID
    display_name: str
    username: Optional[str] = None
    avatar_url: Optional[str] = None
    created_at: datetime


def get_conn():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


# --- Endpoint ---
@app.get("/health")
def health():
    with get_conn() as conn:
        conn.execute("SELECT 1")
    return {"status": "ok"}


@app.post("/users/find-or-create", response_model=UserResponse)
def find_or_create_user(payload: FindOrCreateUserRequest):
    with get_conn() as conn:
        with conn.cursor() as cur:
            # 1. Cerca se l'identità (es. telegram + 123456) esiste già
            cur.execute(
                """
                SELECT u.id, u.display_name, u.username, u.avatar_url, u.created_at
                FROM users u
                JOIN user_identities ui ON ui.user_id = u.id
                WHERE ui.provider = %s AND ui.provider_user_id = %s
                """,
                (payload.provider, payload.provider_user_id),
            )
            existing = cur.fetchone()
            if existing:
                return existing

            # 2. Altrimenti crea l'utente e collega l'identità nella stessa transazione
            cur.execute(
                """
                INSERT INTO users (display_name, username, avatar_url)
                VALUES (%s, %s, %s)
                RETURNING id, display_name, username, avatar_url, created_at
                """,
                (payload.display_name, payload.username, payload.avatar_url),
            )
            new_user = cur.fetchone()

            cur.execute(
                """
                INSERT INTO user_identities (user_id, provider, provider_user_id)
                VALUES (%s, %s, %s)
                """,
                (new_user["id"], payload.provider, payload.provider_user_id),
            )
            conn.commit()
            return new_user


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: UUID):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, display_name, username, avatar_url, created_at
                FROM users
                WHERE id = %s
                """,
                (user_id,),
            )
            user = cur.fetchone()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            return user