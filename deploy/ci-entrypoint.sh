#!/bin/sh
# The SSH key of GitHub Actions can only run this (command="..." in authorized_keys).
# Install: install -m 755 -o root -g root deploy/ci-entrypoint.sh /usr/local/bin/finorbit-ci-deploy
set -eu

case "${SSH_ORIGINAL_COMMAND:-}" in
  "deploy dev") env_name=dev ;;
  "deploy prod") env_name=prod ;;
  *) echo "refused: this key only runs 'deploy dev' or 'deploy prod'" >&2; exit 2 ;;
esac

cd "${FINORBIT_ROOT:-/opt/finorbit}/$env_name"
exec sh deploy/server-deploy.sh up
