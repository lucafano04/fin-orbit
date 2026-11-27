from typing import Optional
from uuid import uuid4

from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse

from app.schemas.neo import ErrorResponse, RiskListResponse
from app.services.esa_client import UpstreamError, fetch_esa_risk_list

router = APIRouter(tags=["ESA NEO"])


@router.get(
    "/risk-list",
    response_model=RiskListResponse,
    responses={502: {"model": ErrorResponse, "description": "ESA NEOCC upstream failure"}},
)
async def get_risk_list(
    request: Request,
    limit: Optional[int] = Query(default=None, ge=1, le=5000),
    offset: int = Query(default=0, ge=0),
):
    request_id = request.headers.get("X-Request-Id", str(uuid4()))
    try:
        as_of, objects = await fetch_esa_risk_list()
    except UpstreamError:
        return JSONResponse(
            status_code=502,
            content={
                "error": {
                    "code": "upstream_error",
                    "message": "Failed to fetch or parse ESA NEO risk list",
                    "request_id": request_id,
                }
            },
        )

    sliced = objects[offset : offset + limit] if limit is not None else objects[offset:]
    return RiskListResponse(
        as_of=as_of,
        total=len(objects),
        limit=limit,
        offset=offset,
        items=sliced,
    )