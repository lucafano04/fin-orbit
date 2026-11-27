from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from app.routers import cache, policies, quotes

import app.models
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db, Base, engine

@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="Fin Orbit - Insurance Data Service", version="0.1.0", lifespan=lifespan)

app.include_router(cache.router)
app.include_router(quotes.router)
app.include_router(policies.router)


@app.get("/health", tags=["Health"])
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}