from fastapi import FastAPI
from app.routers import auth

app = FastAPI(title="Fin Orbit - Auth Service", version="0.2.0")

app.include_router(auth.router)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}