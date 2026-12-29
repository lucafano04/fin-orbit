from fastapi import FastAPI, Request
from app.routers import auth

app = FastAPI(title="Fin Orbit - Auth Service", version="0.2.0")

app.include_router(auth.router)


# prefix added by nginx, without it swagger does not find openapi.json
@app.middleware("http")
async def forwarded_prefix(request: Request, call_next):
    request.scope["root_path"] = request.headers.get("X-Forwarded-Prefix", "")
    return await call_next(request)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}