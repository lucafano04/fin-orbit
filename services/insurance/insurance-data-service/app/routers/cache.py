from datetime import date, datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import EsaCacheMetadata, EsaRiskObjectModel, NasaFeedSnapshot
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
def get_esa_cache(
    request: Request,
    designations: list[str] = Query(
        default_factory=list,
        description="Filter for one or more ESA designations (e.g. ?designations=2008JL3&designations=65803)",
    ),
    start_date: date | None = Query(default=None, description="Filter vi_max_at >= start_date (UTC)"),
    end_date: date | None = Query(default=None, description="Filter vi_max_at <= end_date (UTC)"),
    limit: int | None = Query(default=None, ge=1, description="Maximum number of ESA risk objects to return"),
    offset: int = Query(default=0, ge=0, description="Number of ESA risk objects to skip"),
    db: Session = Depends(get_db),
):
    meta = db.get(EsaCacheMetadata, "esa_risk")
    if not meta:
        return _not_found(request, "No ESA risk data cached")

    stmt = select(EsaRiskObjectModel.__table__)
    if designations:
        print(f"Filtering ESA cache items for designations: {designations}")
        stmt = stmt.where(EsaRiskObjectModel.designation.in_(designations))
    if start_date:
        start_dt = datetime.combine(start_date, datetime.min.time(), tzinfo=timezone.utc)
        stmt = stmt.where(EsaRiskObjectModel.vi_max_at >= start_dt)
    if end_date:
        end_dt = datetime.combine(end_date + timedelta(days=1), datetime.max.time(), tzinfo=timezone.utc)
        stmt = stmt.where(EsaRiskObjectModel.vi_max_at <= end_dt)

    total_count = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0

    stmt = stmt.order_by(EsaRiskObjectModel.vi_max_at).offset(offset)
    if limit is not None:
        stmt = stmt.limit(limit)

    rows = db.execute(stmt).mappings().all()
    now = datetime.now(timezone.utc)

    return EsaCacheResponse(
        fetched_at=_ensure_utc(meta.fetched_at),
        expires_at=_ensure_utc(meta.expires_at),
        is_stale=now >= _ensure_utc(meta.expires_at),
        total=total_count,
        items=rows,
    )


@router.put("/esa-risk", response_model=EsaCacheResponse)
def put_esa_cache(body: EsaCacheUpsert, db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    expires = now + timedelta(hours=body.ttl_hours)

    # 1. Bulk Upsert of all ESA risk objects, con "upsert" for uniqueness on "designation"
    rows_data = [{**item.model_dump(), "synced_at": now} for item in body.items]
    if rows_data:
        stmt = pg_insert(EsaRiskObjectModel).values(rows_data)
        update_cols = {
            c.name: stmt.excluded[c.name]
            for c in EsaRiskObjectModel.__table__.columns
            if c.name != "designation"
        }
        db.execute(
            stmt.on_conflict_do_update(index_elements=["designation"], set_=update_cols)
        )

    # 2. Remove any ESA risk objects that were not included in this upsert (i.e., they are stale)
    db.execute(delete(EsaRiskObjectModel).where(EsaRiskObjectModel.synced_at < now))

    # 3. Upsert of the ESA cache metadata row, con "upsert" for uniqueness on "source"
    meta_stmt = pg_insert(EsaCacheMetadata).values(
        source="esa_risk",
        fetched_at=now,
        expires_at=expires,
        total=len(body.items),
    )
    db.execute(
        meta_stmt.on_conflict_do_update(
            index_elements=["source"],
            set_={
                "fetched_at": meta_stmt.excluded.fetched_at,
                "expires_at": meta_stmt.excluded.expires_at,
                "total": meta_stmt.excluded.total,
            },
        )
    )

    # One single commit for all changes (upsert of risk objects + upsert of metadata)
    db.commit()

    return EsaCacheResponse(
        fetched_at=now,
        expires_at=expires,
        is_stale=False,
        total=len(body.items),
        items=body.items,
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