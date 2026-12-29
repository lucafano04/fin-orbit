#!/bin/sh
# Self-signed certificate for 127.0.0.1 (the Telegram login wants https).
# The tls-init container runs it by itself. By hand: sh infra/nginx/certs/gen-cert.sh [--force]
set -e

# otherwise Git Bash turns /CN=... into a Windows path
export MSYS_NO_PATHCONV=1

command -v openssl >/dev/null 2>&1 || { echo "openssl not found: install it (on Windows it ships with Git for Windows)" >&2; exit 1; }

cd "$(dirname "$0")"
CRT=127.0.0.1.crt
KEY=127.0.0.1.key

# docker creates a folder when the mounted file does not exist
for f in "$CRT" "$KEY"; do
  if [ -d "$f" ]; then rmdir "$f" || { echo "$f is a non-empty directory, remove it by hand" >&2; exit 1; }; fi
done

# nothing to do if it is valid for another 30 days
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
chmod 644 "$CRT" "$KEY"

echo "TLS certificate created in $(pwd): $CRT (public, import it in your browser if you like) and $KEY (private, never commit)"
