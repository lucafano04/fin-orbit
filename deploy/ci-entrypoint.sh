#!/bin/sh
# Forced command of the SSH key that GitHub Actions deploys with (.github/workflows/deploy.yml).
# The key can run exactly two things, "deploy dev" and "deploy prod", never a shell: a leaked key can redeploy, nothing else.
#
# On the server, once (as root), install it where the deploy user cannot modify it:
#   install -m 755 -o root -g root deploy/ci-entrypoint.sh /usr/local/bin/finorbit-ci-deploy
# and in ~deploy/.ssh/authorized_keys put the public key of the workflow as ONE line:
#   command="/usr/local/bin/finorbit-ci-deploy",restrict ssh-ed25519 AAAA... github-actions-finorbit
#
# FINORBIT_ROOT (default /opt/finorbit) is the folder holding the checkouts prod/ and dev/ (see deploy/server-deploy.sh).
set -eu

case "${SSH_ORIGINAL_COMMAND:-}" in
  "deploy dev") env_name=dev ;;
  "deploy prod") env_name=prod ;;
  *) echo "refused: this key only runs 'deploy dev' or 'deploy prod'" >&2; exit 2 ;;
esac

cd "${FINORBIT_ROOT:-/opt/finorbit}/$env_name"
exec sh deploy/server-deploy.sh up
