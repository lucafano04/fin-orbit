from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Quote
from app.schemas import ErrorResponse, QuoteCreate, QuoteResponse

router = APIRouter(prefix="/quotes", tags=["Quotes"])


def _ensure_utc(dt: datetime) -> datetime:
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def _to_response(quote: Quote) -> QuoteResponse:
    now = datetime.now(timezone.utc)
    expires = _ensure_utc(quote.expires_at)
    return QuoteResponse(
        id=quote.id,
        user_id=quote.user_id,
        quote_type=quote.quote_type,
        total_premium=quote.total_premium,
        status=quote.status,
        coverage=quote.payload,
        created_at=_ensure_utc(quote.created_at),
        expires_at=expires
        # is_expired=now > expires,
    )


@router.post("", response_model=QuoteResponse, status_code=201)
def create_quote(body: QuoteCreate, db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    ttl_minutes = body.ttl_minutes if body.ttl_minutes > 0 else 30
    quote = Quote(
        user_id=str(body.user_id) if body.user_id else None,
        quote_type=body.quote_type,
        total_premium=body.total_premium,
        status="open",
        payload=body.coverage.model_dump(mode="json"),
        created_at=now,
        expires_at=now + timedelta(minutes=ttl_minutes),
    )
    db.add(quote)
    db.commit()
    db.refresh(quote)
    return _to_response(quote)


@router.get("", response_model=list[QuoteResponse])
def list_quotes(
    user_id: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
):
    quotes = db.scalars(
        select(Quote)
        .where(Quote.user_id == user_id)
        .order_by(desc(Quote.created_at))
    ).all()
    return [_to_response(q) for q in quotes]


@router.get(
    "/{quote_id}",
    response_model=QuoteResponse,
    responses={404: {"model": ErrorResponse}},
)
def get_quote(quote_id: str, request: Request, db: Session = Depends(get_db)):
    quote = db.get(Quote, quote_id)
    if not quote:
        return JSONResponse(
            status_code=404,
            content={
                "error": {
                    "code": "not_found",
                    "message": f"Quote {quote_id} not found",
                    "request_id": request.headers.get("X-Request-Id", str(uuid4())),
                }
            },
        )
    return _to_response(quote)