# Tiny image that only has openssl: it runs infra/nginx/certs/gen-cert.sh (mounted at /certs) for the tls-init service.
FROM alpine:3.21
RUN apk add --no-cache openssl
