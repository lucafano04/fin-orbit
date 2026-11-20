#!/bin/sh
set -e
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<EOF
CREATE ROLE signals LOGIN PASSWORD '${SIGNALS_DB_PASSWORD}';
CREATE DATABASE signals OWNER signals;
EOF
