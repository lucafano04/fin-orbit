#!/bin/sh
set -e
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<EOF
CREATE ROLE insurance LOGIN PASSWORD '${INSURANCE_DB_PASSWORD}';
CREATE DATABASE insurance OWNER insurance;
EOF
