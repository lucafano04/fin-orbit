#!/bin/sh
# Generate a self-signed TLS certificate for 127.0.0.1 (dev only).
# Telegram Login Widget requires HTTPS; this cert lets it work on localhost.
#
# Usage: cd infra/certs && sh gen-cert.sh
# Output: 127.0.0.1.crt  127.0.0.1.key
#
# After running, trust the cert in your browser:
#   Chrome: Settings → Privacy → Security → Manage Certificates → Authorities → Import 127.0.0.1.crt
#   Firefox: about:preferences#privacy → Certificates → View Certificates → Import
#   macOS:   sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain 127.0.0.1.crt
set -e

openssl req -x509 -nodes -days 825 -newkey rsa:2048 \
  -keyout 127.0.0.1.key \
  -out    127.0.0.1.crt \
  -subj   "/CN=127.0.0.1" \
  -addext "subjectAltName=IP:127.0.0.1"

echo ""
echo "Done. Files created:"
echo "  infra/nginx/certs/127.0.0.1.crt  (public cert — import this into your browser)"
echo "  infra/nginx/certs/127.0.0.1.key  (private key — never commit)"