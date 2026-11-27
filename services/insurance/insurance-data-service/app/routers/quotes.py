from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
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
        coverage_amount=quote.coverage_amount,
        term_months=quote.term_months,
        risk_score=quote.risk_score,
        premium_amount=quote.premium_amount,
        currency=quote.currency,
        neo_snapshot_ref=quote.neo_snapshot_ref,
        created_at=_ensure_utc(quote.created_at),
        expires_at=expires,
        is_expired=now >= expires,
    )


@router.post("", response_model=QuoteResponse, status_code=201)
def create_quote(body: QuoteCreate, db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    quote = Quote(
        coverage_amount=body.coverage_amount,
        term_months=body.term_months,
        risk_score=body.risk_score,
        premium_amount=body.premium_amount,
        currency=body.currency.upper(),
        neo_snapshot_ref=body.neo_snapshot_ref,
        created_at=now,
        expires_at=now + timedelta(hours=body.ttl_hours),
    )
    db.add(quote)
    db.commit()
    db.refresh(quote)
    return _to_response(quote)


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