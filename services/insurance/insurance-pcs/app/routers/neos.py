from datetime import date
from uuid import uuid4

from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse

from app.schemas.neo import (
    EsaRiskResponse,
    NasaCloseApproachesResponse,
)
from app.schemas.error import ErrorResponse
from app.services import neo_adapter_client, neo_orchestrator

router = APIRouter(prefix="/neos", tags=["NEOs"])


@router.get(
    "/esa-risk",
    response_model=EsaRiskResponse,
    responses={502: {"model": ErrorResponse}},
)
async def esa_risk(
    request: Request,
    designations: list[str] = Query(
        default_factory=list,
        description="Filter for one or more ESA designations (e.g. ?designations=2008JL3&designations=65803)",
    ),
    limit: int | None = Query(default=None, ge=1, description="Maximum number of ESA risk objects to return"),
    offset: int = Query(default=0, ge=0, description="Number of ESA risk objects to skip"),
    force_refresh: bool = Query(default=False, description="Force refresh from upstream, bypassing cache"),
):
    request_id = request.headers.get("X-Request-Id", str(uuid4()))
    return await neo_orchestrator.get_esa_risk_list(
        request_id=request_id,
        force_refresh=force_refresh,
        designations=designations,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/nasa-close-approaches",
    response_model=NasaCloseApproachesResponse,
    responses={429: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
)
async def nasa_close_approaches(
    request: Request,
    start_date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: date | None = Query(default=None, description="End date (YYYY-MM-DD), defaults to start_date"),
    force_refresh: bool = Query(default=False, description="Force refresh from upstream, bypassing cache"),
):
    effective_end = end_date or start_date
    request_id = request.headers.get("X-Request-Id", str(uuid4()))
    try:
        return await neo_orchestrator.get_nasa_close_approaches(
            start_date=start_date,
            end_date=effective_end,
            request_id=request_id,
            force_refresh=force_refresh,
        )
    except neo_adapter_client.RateLimitError as e:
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