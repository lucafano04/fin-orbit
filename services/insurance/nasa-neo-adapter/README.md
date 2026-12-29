# NASA NEO Adapter

Adapter for the NASA NeoWs `/feed` API. Fetches near-Earth object close approaches for a date range (max 7 days) and exposes them as normalised JSON at `GET /close-approaches`.

- **Layer:** Adapter (`insurance` area)
- **Port:** `8105`

## Environment variables
| Variable | Default | Description |
| --- | --- | --- |
| `NASA_API_KEY` | none | key from `api.nasa.gov` (`DEMO_KEY` works, with a low limit) |
| `NASA_BASE_URL` | `https://api.nasa.gov/neo/rest/v1` | Upstream base URL |
| `UPSTREAM_TIMEOUT_SECONDS` | `10.0` | HTTP timeout toward NASA |

## Endpoints
```bash
# Health check
curl -s http://localhost:8105/health

# Close approaches for a single day
curl -s "http://localhost:8105/close-approaches?start_date=2026-11-24"

# Close approaches for a range (max 7 days)
curl -s "http://localhost:8105/close-approaches?start_date=2026-11-24&end_date=2026-11-26"
```
