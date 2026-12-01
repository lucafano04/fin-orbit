#!/bin/sh
# Self-signed TLS certificate for 127.0.0.1 (dev only). Telegram Login Widget requires HTTPS; this lets it work locally.
#
# You normally do NOT run this by hand: the `tls-init` service of infra/compose.common.yml runs it before nginx starts,
# inside a container (no openssl needed on the host). It is idempotent: a valid certificate is left alone.
# By hand (any directory, any OS with openssl; on Windows it ships with Git for Windows):
#   sh infra/nginx/certs/gen-cert.sh            # create it if missing, expired or not matching its key
#   sh infra/nginx/certs/gen-cert.sh --force    # always create a new one
# Output, next to this script: 127.0.0.1.crt  127.0.0.1.key  (git-ignored). To use your own certificate for another
# host, put your files here under these two names: a valid pair is never overwritten.
#
# Browsers show a warning for a self-signed certificate: accept it once (open https://127.0.0.1/, not localhost) or import
# 127.0.0.1.crt as trusted:
#   Chrome: Settings → Privacy → Security → Manage Certificates → Authorities → Import
#   Firefox: about:preferences#privacy → Certificates → View Certificates → Import
#   macOS:   sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain 127.0.0.1.crt
set -e

# Git Bash on Windows rewrites an argument that starts with "/" (like -subj "/CN=...") into a Windows path
export MSYS_NO_PATHCONV=1

command -v openssl >/dev/null 2>&1 || { echo "openssl not found: install it (on Windows it ships with Git for Windows)" >&2; exit 1; }

cd "$(dirname "$0")"
CRT=127.0.0.1.crt
KEY=127.0.0.1.key

# A directory here is what Docker leaves behind when a file bind mount source did not exist: remove it if empty.
for f in "$CRT" "$KEY"; do
  if [ -d "$f" ]; then rmdir "$f" || { echo "$f is a non-empty directory, remove it by hand" >&2; exit 1; }; fi
done

# valid for at least 30 more days, and the key belongs to the certificate
if [ "$1" != "--force" ] && [ -s "$CRT" ] && [ -s "$KEY" ] \
  && openssl x509 -in "$CRT" -noout -checkend 2592000 >/dev/null 2>&1 \
  && [ "$(openssl x509 -in "$CRT" -noout -pubkey | openssl sha256)" = "$(openssl pkey -in "$KEY" -pubout | openssl sha256)" ]; then
  echo "TLS certificate $CRT is present and valid: nothing to do (--force to replace it)"
  exit 0
fi

openssl req -x509 -nodes -days 825 -newkey rsa:2048 \
  -keyout "$KEY" \
  -out    "$CRT" \
  -subj   "/CN=127.0.0.1" \
  -addext "subjectAltName=IP:127.0.0.1"
chmod 644 "$CRT" "$KEY" # readable on the host too (the container writes them as root); a dev certificate for 127.0.0.1 only

echo "TLS certificate created in $(pwd): $CRT (public, import it in your browser if you like) and $KEY (private, never commit)"
