# Fin Orbit

Project for the Service Design and Engineering course, University of Trento, 2026/27.
Alessandro Cornella and Luca Facchini.

Fin Orbit has two parts:

- **Insurance**: quotes and policies against asteroid impacts, using the data of ESA and NASA. The policy can be downloaded as a PDF.
- **Signals**: buy / hold / sell for the biggest S&P 500 companies, based on the daily horoscope of their CEO.

Quotes and signals can be seen by anyone. To buy a policy or save favourite companies you log in with Telegram.

Premiums and signals are obviously not real, don't use them to invest.

## Run it

You only need Docker.

```
cp .env.example .env
docker compose up -d --build
```

The first build takes a few minutes. Then open https://127.0.0.1 and accept the certificate, which is self-signed.
Don't use `localhost`: the Telegram login only works with `127.0.0.1`.

`docker compose down` stops everything, with `-v` it also deletes the databases.

To start only one area change `COMPOSE_PROFILES` in `.env` (`common` is always needed).

It is also online: https://finorbit.facchini-pu.it

## Services

| Layer | Common | Insurance | Signals |
|---|---|---|---|
| Process-centric | | insurance-pcs (8100) | signals-pcs (8200) |
| Business logic | auth-service (8001) | premium-service (8103), policy-pdf-service (8104) | sentiment-service (8204) |
| Data | user-data-service (8002) | insurance-data-service (8102) | signals-data-service (8203) |
| Adapter | | esa-neo-adapter (8101), nasa-neo-adapter (8105) | wikidata-adapter (8201), horoscope-adapter (8202) |

The browser only talks to nginx, which serves the web app and forwards `/api/auth`, `/api/insurance` and `/api/signals`.
The two PCS never call each other. There is one PostgreSQL with a separate database for each data service.

Common and Insurance are in Python (FastAPI), Signals in TypeScript (Fastify), the web app in Vue with Quasar.

External sources: ESA risk list, NASA NeoWs, Wikidata, freehoroscopeapi.com, Telegram for the login.

## API

The OpenAPI files are in [docs/api](docs/api). With the project running there is also Swagger:

- https://127.0.0.1/api/auth/docs
- https://127.0.0.1/api/insurance/docs
- https://127.0.0.1/api/signals/docs

## Tests

Node 24 for Signals and `frontend`, from the folder of the service:

```
npm ci
npm test
```

Python 3.14 for the others:

```
pip install -r requirements.txt pytest httpx2
python -m pytest tests
```

The PDF tests need the DejaVu fonts, so on Windows they fail. GitHub Actions runs everything on each pull request.

## Folders

- `frontend`: web app
- `services`: one folder per service, grouped by area
- `infra`: nginx and postgres
- `deploy`: scripts for our server

## Authors
| Component | Author |
|---|---|
| Insurance services | Alessandro Cornella |
| Signals services | Luca Facchini |
| Auth and User-data services | Alessandro Cornella & Luca Facchini |
| Fronted | Luca Facchini & Alessandro Cornella |
