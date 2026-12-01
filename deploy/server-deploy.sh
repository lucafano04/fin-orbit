#!/bin/sh
# Fin Orbit: deploy ONE environment on the server. In front of it Apache terminates HTTPS and proxies to the nginx of the
# stack, which listens on 127.0.0.1:<https-port> only (see docker-compose.server.yml and deploy/apache/vhost.template.conf).
#
# One checkout per environment, each with its own .env, containers, network and volumes:
#   /opt/finorbit/prod   branch main   https://finorbit.facchini-pu.it       127.0.0.1:8480
#   /opt/finorbit/dev    branch dev    https://finorbit-dev.facchini-pu.it   127.0.0.1:8481
# Needs on the server: docker with compose v2, git, curl, openssl (python3 makes the port check stricter).
#
#   sh deploy/server-deploy.sh init <prod|dev> <hostname> <https-port>   once per checkout: writes .env with random secrets
#   sh deploy/server-deploy.sh up [--no-pull]                            every deploy: pull, validate, build, start, check
#   sh deploy/server-deploy.sh apache [--http-only] [cert-dir]           prints the Apache virtual host(s) of this checkout
#   sh deploy/server-deploy.sh status | logs [service ...] | down
#
# First time, prod:  git clone -b main <repo-url> /opt/finorbit/prod && cd /opt/finorbit/prod
#                    sh deploy/server-deploy.sh init prod finorbit.facchini-pu.it 8480 && sh deploy/server-deploy.sh up
# First time, dev:   git clone -b dev  <repo-url> /opt/finorbit/dev  && cd /opt/finorbit/dev
#                    sh deploy/server-deploy.sh init dev finorbit-dev.facchini-pu.it 8481 && sh deploy/server-deploy.sh up
# Later deploys:     cd /opt/finorbit/<env> && sh deploy/server-deploy.sh up
# Rollback:          git checkout <older-commit> && sh deploy/server-deploy.sh up --no-pull
#
# Environment variable BACKEND (apache subcommand): where Apache reaches nginx, default 127.0.0.1:<https-port>.
set -eu

cd "$(dirname "$0")/.."

die() { echo "error: $*" >&2; exit 1; }

# value of KEY in .env (empty when absent)
envget() { grep "^$1=" .env 2>/dev/null | tail -n 1 | cut -d= -f2-; }

# set KEY=VALUE in .env, in place (values here never contain characters special to sed: hex, host names, numbers)
envset() {
  if grep -q "^$1=" .env; then
    sed "s|^$1=.*|$1=$2|" .env > .env.tmp && mv .env.tmp .env
  else
    printf '%s=%s\n' "$1" "$2" >> .env
  fi
}

rand() {
  if command -v openssl >/dev/null 2>&1; then openssl rand -hex 24
  else head -c 24 /dev/urandom | od -An -tx1 | tr -d ' \n'; fi
}

init() {
  [ $# -eq 3 ] || die "usage: sh deploy/server-deploy.sh init <prod|dev> <hostname> <https-port>"
  env_name=$1; host=$2; port=$3
  case "$env_name" in prod|dev) ;; *) die "environment must be prod or dev" ;; esac
  case "$port" in ''|*[!0-9]*) die "https-port must be a number" ;; esac
  # the database passwords are used ONCE, when the volume is created: overwriting them later would lock everything out
  [ ! -e .env ] || die ".env already exists and holds the secrets the databases were created with: edit it by hand"
  cp .env.example .env
  for key in JWT_SECRET POSTGRES_PASSWORD USERDATA_DB_PASSWORD AUTH_DB_PASSWORD INSURANCE_DB_PASSWORD SIGNALS_DB_PASSWORD; do
    envset "$key" "$(rand)"
  done
  envset ENV "$env_name"
  envset PUBLIC_BASE_URL "https://$host"
  {
    printf '\n# --- server (written by deploy/server-deploy.sh init) ---\n'
    printf 'COMPOSE_PATH_SEPARATOR=:\n'
    printf 'COMPOSE_FILE=docker-compose.yml:docker-compose.server.yml\n'
    printf 'COMPOSE_PROJECT_NAME=finorbit-%s\n' "$env_name"
    printf 'HTTPS_PORT=%s\n' "$port"
  } >> .env
  chmod 600 .env
  echo ".env written for $env_name ($host, nginx on 127.0.0.1:$port) with random secrets. Check it:"
  echo "  - TELEGRAM_CLIENT_ID: the bot must allow https://$host/ in BotFather"
  echo "  - NASA_API_KEY is NASA's public DEMO_KEY: put your own for real use"
  echo "  - COMPOSE_PROFILES: which areas run (common,insurance,signals)"
  echo "Then: sh deploy/server-deploy.sh up"
}

pull() {
  if git rev-parse --abbrev-ref --symbolic-full-name '@{u}' >/dev/null 2>&1; then
    git fetch --quiet --prune
    git merge --ff-only '@{u}' >/dev/null || die "cannot fast-forward (local changes or diverged history): fix this checkout by hand"
  else
    echo "no upstream branch configured here: not pulling"
  fi
  echo "deploying $(git rev-parse --abbrev-ref HEAD) @ $(git log -1 --format='%h %s')"
}

# NOTHING but nginx on the loopback interface may be published: auth-service, user-data-service and the dev ports have no TLS
# and no authentication in front of them. Checked on the configuration BEFORE starting and on the containers AFTER.
check_ports_before() {
  # "exists" is not enough: on Windows python3 can be a Microsoft Store stub that fails when run
  if ! python3 -c 'pass' >/dev/null 2>&1; then
    echo "python3 is not usable: skipping the static port check (the check on the running containers still runs)"
    return 0
  fi
  docker compose config --format json | python3 -c '
import json, sys
bad = []
for name, svc in json.load(sys.stdin)["services"].items():
    for p in svc.get("ports", []):
        if p.get("host_ip") != "127.0.0.1":
            bad.append("{}: {}:{}".format(name, p.get("host_ip") or "0.0.0.0", p.get("published")))
if bad:
    sys.exit("these services publish ports outside 127.0.0.1 (add them to docker-compose.server.yml):\n  " + "\n  ".join(bad))
' || die "refusing to start"
}

check_ports_after() {
  project=$(envget COMPOSE_PROJECT_NAME)
  exposed=$(docker ps --filter "label=com.docker.compose.project=$project" --format '{{.Names}} {{.Ports}}' | grep -E '(0\.0\.0\.0|\[::\]):[0-9]+->' || true)
  [ -z "$exposed" ] || { echo "$exposed" >&2; die "containers listen on all interfaces: run 'sh deploy/server-deploy.sh down' and fix docker-compose.server.yml"; }
}

wait_healthy() {
  port=$(envget HTTPS_PORT)
  profiles=$(envget COMPOSE_PROFILES)
  i=0
  while [ "$i" -lt 60 ]; do
    if curl -fsk "https://127.0.0.1:$port/api/auth/health" >/dev/null 2>&1; then
      case "$profiles" in
        *signals*) curl -fsk "https://127.0.0.1:$port/api/signals/health" >/dev/null 2>&1 || { i=$((i + 1)); sleep 3; continue; } ;;
      esac
      echo "healthy: https://127.0.0.1:$port/api/auth/health$(case "$profiles" in *signals*) echo ' and /api/signals/health' ;; esac)"
      return 0
    fi
    i=$((i + 1)); sleep 3
  done
  die "not healthy after 3 minutes: sh deploy/server-deploy.sh status / logs"
}

up() {
  [ -f .env ] || die "no .env here: run 'sh deploy/server-deploy.sh init ...' first"
  [ -n "$(envget HTTPS_PORT)" ] && [ -n "$(envget COMPOSE_PROJECT_NAME)" ] || die ".env has no server section: it was not written by init"
  [ "${1:-}" = "--no-pull" ] || pull
  docker compose config -q || die "the compose configuration is not valid"
  check_ports_before
  docker compose up -d --build --remove-orphans
  check_ports_after
  wait_healthy
  docker image prune -f >/dev/null
  echo "done. Apache must proxy $(envget PUBLIC_BASE_URL) to 127.0.0.1:$(envget HTTPS_PORT) (sh deploy/server-deploy.sh apache)"
}

apache() {
  [ -f .env ] || die "no .env here: run init first"
  # --http-only: just the :80 block, to be installed BEFORE the certificate exists (the :443 block would not load without it)
  only80=0
  if [ "${1:-}" = "--http-only" ]; then only80=1; shift; fi
  host=$(envget PUBLIC_BASE_URL | sed 's|^https://||; s|/.*$||')
  port=$(envget HTTPS_PORT)
  [ -n "$host" ] && [ -n "$port" ] || die ".env has no PUBLIC_BASE_URL / HTTPS_PORT"
  sed -e "s|@HOST@|$host|g" \
      -e "s|@ENV@|$(envget ENV)|g" \
      -e "s|@BACKEND@|${BACKEND:-127.0.0.1:$port}|g" \
      -e "s|@CERT_DIR@|${1:-/etc/letsencrypt/live/$host}|g" \
      deploy/apache/vhost.template.conf |
    if [ "$only80" = 1 ]; then sed '/^<VirtualHost \*:443>/,$d'; else cat; fi
}

cmd=${1:-}
[ $# -eq 0 ] || shift
case "$cmd" in
  init) init "$@" ;;
  up) up "$@" ;;
  apache) apache "$@" ;;
  status) docker compose ps ;;
  logs) docker compose logs --tail=100 "$@" ;;
  down) docker compose down ;;
  *) sed -n '2,24p' "$0" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
