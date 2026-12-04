from fastapi import FastAPI

from app.routers import pdf

app = FastAPI(
    title="Insurance Policy PDF Service",
    version="0.1.0",
)

app.include_router(pdf.router)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
