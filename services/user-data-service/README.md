# user-data-service

Utenti e account collegati (porta 8002, database `userdata`).

- `POST /users/find-or-create`: chiamato da `auth-service` a ogni login
- `GET /users/{user_id}`

Non controlla il login, quindi non è raggiungibile da nginx. Le tabelle sono create da `infra/postgres/init/10-common.sh`.
