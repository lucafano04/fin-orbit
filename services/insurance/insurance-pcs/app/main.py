from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.routers import neos, policies, quotes
from app.services.data_service_client import (
    DataServiceError,
    DataServiceValidationError,
)
from app.services.neo_adapter_client import (
    UpstreamError,
    UpstreamValidationError,
)
from app.services.pdf_client import PdfServiceError

app = FastAPI(
    title="Insurance Process-Centric Service",
    version="0.1.0",
)


# prefix added by nginx, without it swagger does not find openapi.json
@app.middleware("http")
async def forwarded_prefix(request: Request, call_next):
    request.scope["root_path"] = request.headers.get("X-Forwarded-Prefix", "")
    return await call_next(request)


@app.exception_handler(UpstreamError)
async def upstream_error_handler(request: Request, exc: UpstreamError):
    return JSONResponse(
        status_code=502,
        content={
            "error": {
                "code": "upstream_error",
                "message": str(exc),
                "request_id": request.headers.get("X-Request-Id", str(uuid4())),
            }
        },
    )


@app.exception_handler(DataServiceError)
async def data_service_error_handler(request: Request, exc: DataServiceError):
    return JSONResponse(
        status_code=502,
        content={
            "error": {
                "code": "data_service_error",
                "message": str(exc),
                "request_id": request.headers.get("X-Request-Id", str(uuid4())),
            }
        },
    )


@app.exception_handler(PdfServiceError)
async def pdf_service_error_handler(request: Request, exc: PdfServiceError):
    return JSONResponse(
        status_code=502,
        content={
            "error": {
                "code": "pdf_service_error",
                "message": str(exc),
                "request_id": request.headers.get("X-Request-Id", str(uuid4())),
            }
        },
    )


@app.exception_handler(DataServiceValidationError)
async def data_service_validation_error_handler(
    request: Request, exc: DataServiceValidationError
):
    message = exc.detail if isinstance(exc.detail, str) else "Data service validation failed"
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.error_code,
                "message": message,
                "detail": exc.detail,
                "request_id": request.headers.get("X-Request-Id", str(uuid4())),
            }
        },
    )


@app.exception_handler(UpstreamValidationError)
async def upstream_validation_error_handler(
    request: Request, exc: UpstreamValidationError
):
    if isinstance(exc.detail, dict) and isinstance(exc.detail.get("error"), dict):
        upstream_error = exc.detail["error"]
        message = upstream_error.get("message", "Upstream validation failed")
        detail = exc.detail
    else:
        message = exc.detail if isinstance(exc.detail, str) else "Upstream validation failed"
        detail = exc.detail

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.error_code,
                "message": message,
                "detail": detail,
                "request_id": request.headers.get("X-Request-Id", str(uuid4())),
            }
        },
    )


app.include_router(neos.router)
app.include_router(quotes.router)
app.include_router(policies.router)