from fastapi import FastAPI
from app.routers import close_approaches

app = FastAPI(title="Fin Orbit - NASA NEO Adapter", version="0.1.0")

app.include_router(close_approaches.router)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}