from datetime import date, datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import EsaRiskSnapshot, NasaFeedSnapshot
from app.schemas import (
    ErrorResponse,
    EsaCacheResponse,
    EsaCacheUpsert,
    NasaCacheResponse,
    NasaCacheUpsert,
)

router = APIRouter(prefix="/cache", tags=["NEO Cache"])


def _ensure_utc(dt: datetime) -> datetime:
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def _not_found(request: Request, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={
            "error": {
                "code": "cache_miss",
                "message": message,
                "request_id": request.headers.get("X-Request-Id", str(uuid4())),
            }
        },
    )


@router.get(
    "/esa-risk",
    response_model=EsaCacheResponse,
    responses={404: {"model": ErrorResponse}},
)
def get_esa_cache(request: Request, db: Session = Depends(get_db)):
    snap = db.scalars(
        select(EsaRiskSnapshot).order_by(desc(EsaRiskSnapshot.fetched_at)).limit(1)
    ).first()
    if not snap:
        return _not_found(request, "No ESA risk snapshot cached")

    now = datetime.now(timezone.utc)
    return EsaCacheResponse(
        fetched_at=_ensure_utc(snap.fetched_at),
        expires_at=_ensure_utc(snap.expires_at),
        is_stale=now >= _ensure_utc(snap.expires_at),
        total=snap.total,
        items=snap.payload,
    )


@router.put("/esa-risk", response_model=EsaCacheResponse)
def put_esa_cache(body: EsaCacheUpsert, db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    items_payload = [item.model_dump(mode="json") for item in body.items]
    snap = EsaRiskSnapshot(
        fetched_at=now,
        expires_at=now + timedelta(hours=body.ttl_hours),
        total=len(body.items),
        payload=items_payload,
    )
    db.add(snap)
    db.commit()
    db.refresh(snap)

    return EsaCacheResponse(
        fetched_at=_ensure_utc(snap.fetched_at),
        expires_at=_ensure_utc(snap.expires_at),
        is_stale=False,
        total=snap.total,
        items=snap.payload,
    )


@router.get(
    "/nasa-feed",
    response_model=NasaCacheResponse,
    responses={404: {"model": ErrorResponse}},
)
def get_nasa_cache(
    request: Request,
    start_date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: date = Query(default=None,
            description="End date (YYYY-MM-DD). Defaults to start_date."),
    db: Session = Depends(get_db),
):
    if end_date is None:
        end_date = start_date

    snap = db.scalars(
        select(NasaFeedSnapshot).where(
            NasaFeedSnapshot.start_date == start_date,
            NasaFeedSnapshot.end_date == end_date,
        )
    ).first()
    if not snap:
        return _not_found(request, f"No NASA feed cached for {start_date}..{end_date}")

    now = datetime.now(timezone.utc)
    return NasaCacheResponse(
        start_date=snap.start_date,
        end_date=snap.end_date,
        fetched_at=_ensure_utc(snap.fetched_at),
        expires_at=_ensure_utc(snap.expires_at),
        is_stale=now >= _ensure_utc(snap.expires_at),
        total=snap.total,
        items=snap.payload,
    )


@router.put("/nasa-feed", response_model=NasaCacheResponse)
def put_nasa_cache(body: NasaCacheUpsert, db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    expires = now + timedelta(hours=body.ttl_hours)
    items_payload = [item.model_dump(mode="json") for item in body.items]

    snap = db.scalars(
        select(NasaFeedSnapshot).where(
            NasaFeedSnapshot.start_date == body.start_date,
            NasaFeedSnapshot.end_date == body.end_date,
        )
    ).first()

    if snap:
        snap.fetched_at = now
        snap.expires_at = expires
        snap.total = len(body.items)
        snap.payload = items_payload
    else:
        snap = NasaFeedSnapshot(
            start_date=body.start_date,
            end_date=body.end_date,
            fetched_at=now,
            expires_at=expires,
            total=len(body.items),
            payload=items_payload,
        )
        db.add(snap)

    db.commit()
    db.refresh(snap)

    return NasaCacheResponse(
        start_date=snap.start_date,
        end_date=snap.end_date,
        fetched_at=_ensure_utc(snap.fetched_at),
        expires_at=_ensure_utc(snap.expires_at),
        is_stale=False,
        total=snap.total,
        items=snap.payload,
    )