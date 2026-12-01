from uuid import uuid4
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_user_id, require_current_user_id
from app.schemas.error import ErrorResponse
from app.schemas.quote import EsaQuoteRequest, RangeQuoteRequest, QuoteResponse
from app.services import neo_adapter_client, premium_client, quote_orchestrator

router = APIRouter(
    prefix="/quotes",
    tags=["Quotes"],
    responses={
        400: {"model": ErrorResponse, "description": "Invalid policy parameters"},
        401: {"description": "Missing or invalid Bearer token"},
        422: {"description": "Premium service validation error"},
        404: {"model": ErrorResponse, "description": "Asteroid not found"},
        502: {"model": ErrorResponse, "description": "Upstream service error"},
        503: {"description": "auth-service unavailable"},
    },
)


def _err(status_code: int, code: str, message: str, request_id: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message, "request_id": request_id}},
    )


def _validation_err(exc: premium_client.PremiumValidationError, request_id: str) -> JSONResponse:
    message = exc.detail if isinstance(exc.detail, str) else "Premium service validation failed"
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.error_code,
                "message": message,
                "detail": exc.detail,
                "request_id": request_id,
            }
        },
    )



@router.post("/esa", response_model=QuoteResponse)
async def quote_esa(
    body: EsaQuoteRequest,
    request: Request,
    user_id: str | None = Depends(get_current_user_id),
):
    request_id = request.headers.get("X-Request-Id", str(uuid4()))
    try:
        return await quote_orchestrator.create_esa_quote(body, request_id, user_id=user_id)
    except quote_orchestrator.AsteroidNotFoundError as e:
        return _err(404, "asteroid_not_found", str(e), request_id)
    except premium_client.PremiumValidationError as e:
        return _validation_err(e, request_id)
    except premium_client.PremiumServiceError as e:
        return _err(502, "premium_service_error", str(e), request_id)



@router.post("/range", response_model=QuoteResponse)
async def quote_range(
    body: RangeQuoteRequest,
    request: Request,
    user_id: str | None = Depends(get_current_user_id),
):
    request_id = request.headers.get("X-Request-Id", str(uuid4()))
    try:
        return await quote_orchestrator.create_range_quote(body, request_id, user_id=user_id)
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
    except premium_client.PremiumValidationError as e:
        return _validation_err(e, request_id)
    except premium_client.PremiumServiceError as e:
        return _err(502, "premium_service_error", str(e), request_id)


@router.get(
    "/{quote_id}",
    response_model=QuoteResponse,
    responses={404: {"model": ErrorResponse, "description": "Quote not found"}},
)
async def get_quote(
    quote_id: str,
    request: Request,
    user_id: str | None = Depends(get_current_user_id),
):
    request_id = request.headers.get("X-Request-Id", str(uuid4()))
    try:
        return await quote_orchestrator.get_quote(quote_id, request_id, user_id=user_id)
    except quote_orchestrator.QuoteNotFoundError as e:
        return _err(404, "not_found", str(e), request_id)


@router.get("", response_model=list[QuoteResponse])
async def list_quotes(
    request: Request,
    user_id: str = Depends(require_current_user_id),
):
    request_id = request.headers.get("X-Request-Id", str(uuid4()))
    return await quote_orchestrator.list_quotes(user_id=user_id, request_id=request_id)