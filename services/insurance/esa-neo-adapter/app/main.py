from fastapi import FastAPI
from app.routers import risk_list

app = FastAPI(title="Fin Orbit - ESA NEO Adapter", version="0.1.0")

app.include_router(risk_list.router)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}