from datetime import date, datetime, timezone
from typing import Optional
from uuid import uuid4

from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse

from app.schemas.neo import CloseApproachesResponse, RateLimitStatusResponse, ErrorResponse
from app.services.nasa_client import RateLimitError, UpstreamError, fetch_close_approaches, get_rate_limit_status

router = APIRouter(tags=["NASA NEO"])


@router.get(
    "/close-approaches",
    response_model=CloseApproachesResponse,
    responses={
        422: {"model": ErrorResponse, "description": "Invalid date range (max 7 days)"},
        429: {"model": ErrorResponse, "description": "NASA NeoWs rate limit reached"},
        502: {"model": ErrorResponse, "description": "NASA NeoWs upstream failure"},
    },
)
async def get_close_approaches(
    request: Request,
    start_date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(
        default=None,
        description="End date (YYYY-MM-DD). Defaults to start_date. Max 7 days after start_date.",
    ),
):
    request_id = request.headers.get("X-Request-Id", str(uuid4()))
    effective_end = end_date or start_date

    if effective_end < start_date or (effective_end - start_date).days > 7:
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "validation_error",
                    "message": "end_date must be between start_date and 7 days after start_date",
                    "request_id": request_id,
                }
            },
        )

    try:
        objects = await fetch_close_approaches(start_date, effective_end)
    except RateLimitError as e:
        return JSONResponse(
            status_code=429,
            headers={"Retry-After": str(e.retry_after)},
            content={
                "error": {
                    "code": "upstream_rate_limit_reached",
                    "message": str(e),
                    "request_id": request_id,
                }
            },
        )
    except UpstreamError as e:
        return JSONResponse(
            status_code=502,
            content={
                "error": {
                    "code": "upstream_error",
                    "message": f"Failed to fetch or parse NASA NeoWs close approaches. Error: {e}",
                    "request_id": request_id,
                }
            },
        )

    return CloseApproachesResponse(
        start_date=start_date,
        end_date=effective_end,
        as_of=datetime.now(timezone.utc),
        total=len(objects),
        items=objects,
    )


@router.get(
    "/rate-limit-status",
    response_model=RateLimitStatusResponse,
)
def get_rate_limit_status_endpoint():
    return get_rate_limit_status()