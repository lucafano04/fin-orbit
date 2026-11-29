from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.schemas.exceptions import PolicyError
from app.routers import premium

app = FastAPI(
    title="Insurance Premium Service",
    version="0.1.0",
)

app.include_router(premium.router)

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}

@app.exception_handler(PolicyError)
async def policy_error_handler(request: Request, exc: PolicyError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error_code": exc.error_code, "detail": exc.detail},
    )