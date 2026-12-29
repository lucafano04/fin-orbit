# auth-service

Login con Telegram (porta 8001).

- `POST /telegram`: riceve l'`id_token` di Telegram, lo verifica e restituisce un nostro JWT (dura 24 ore)
- `GET /me`: utente a cui appartiene il token. Lo usano anche i due PCS per sapere chi sta chiamando

Gli utenti sono salvati da `user-data-service`. Variabili: `TELEGRAM_CLIENT_ID`, `JWT_SECRET`.
