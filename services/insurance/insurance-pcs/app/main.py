from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.routers import neos
from app.services.data_service_client import DataServiceError
from app.services.neo_adapter_client import UpstreamError

app = FastAPI(
    title="Insurance Process-Centric Service",
    version="0.1.0",
)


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


app.include_router(neos.router)