from datetime import date, datetime, timezone
from typing import Optional
from uuid import uuid4

from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse

from app.schemas.neo import CloseApproachesResponse, ErrorResponse
from app.services.nasa_client import UpstreamError, fetch_close_approaches

router = APIRouter(tags=["NASA NEO"])


@router.get(
    "/close-approaches",
    response_model=CloseApproachesResponse,
    responses={
        422: {"model": ErrorResponse, "description": "Invalid date range (max 7 days)"},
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
    except UpstreamError:
        return JSONResponse(
            status_code=502,
            content={
                "error": {
                    "code": "upstream_error",
                    "message": "Failed to fetch or parse NASA NeoWs close approaches",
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