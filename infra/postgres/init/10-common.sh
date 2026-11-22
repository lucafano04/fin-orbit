#!/bin/sh
# Creates the userdata and auth databases, roles, and schemas.
# Runs once on first postgres volume start (docker compose down -v to reset).
set -e

# ── userdata (user-data-service) ─────────────────────────────────────────────
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<EOF
CREATE ROLE userdata LOGIN PASSWORD '${USERDATA_DB_PASSWORD}';
CREATE DATABASE userdata OWNER userdata;
EOF

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname userdata <<EOF
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
GRANT ALL ON SCHEMA public TO userdata;

SET ROLE userdata;

CREATE TABLE IF NOT EXISTS users (
    id           UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    display_name TEXT        NOT NULL,
    username     TEXT        NOT NULL,
    email        TEXT,        
    avatar_url   TEXT,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS user_identities (
    provider         TEXT NOT NULL,
    provider_user_id TEXT NOT NULL,
    user_id          UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    PRIMARY KEY (provider, provider_user_id)
);
RESET ROLE;
EOF

# ── auth (auth-service — OAuth state store) ───────────────────────────────────
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<EOF
CREATE ROLE authsvc LOGIN PASSWORD '${AUTH_DB_PASSWORD}';
CREATE DATABASE auth OWNER authsvc;
EOF

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname auth <<EOF
GRANT ALL ON SCHEMA public TO authsvc;

SET ROLE authsvc;

CREATE TABLE IF NOT EXISTS oauth_states (
    state         TEXT        PRIMARY KEY,
    code_verifier TEXT,          -- Google PKCE; NULL for GitHub (state-only)
    provider      TEXT        NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

RESET ROLE;
EOF
# -- Automatically purge states older than 10 minutes (cleaned up on use anyway).
# -- A cron or pg_cron could do this; for dev a manual DELETE is fine.

