#!/bin/sh
# One database + role per data service. Dev A / Dev B: copy this file as 20-insurance.sh / 30-signals.sh.
set -e
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<EOF
CREATE ROLE userdata LOGIN PASSWORD '${USERDATA_DB_PASSWORD}';
CREATE DATABASE userdata OWNER userdata;
EOF
