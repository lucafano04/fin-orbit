#!/bin/sh
set -e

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
    username     TEXT,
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
