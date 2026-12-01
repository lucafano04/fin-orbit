from datetime import date, datetime, time, timezone
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Policy, Quote
from app.schemas import (
    ErrorResponse,
    PolicyCreate,
    PolicyResponse,
    PolicyStatusUpdate,
)

router = APIRouter(prefix="/policies", tags=["Policies"])


def _ensure_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def _error(request: Request, status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "request_id": request.headers.get("X-Request-Id", str(uuid4())),
            }
        },
    )


def _to_response(policy: Policy) -> PolicyResponse:
    return PolicyResponse(
        id=policy.id,
        quote_id=policy.quote_id,
        user_id=policy.user_id,
        policy_type=policy.policy_type,
        total_premium=policy.total_premium,
        coverage_start_date=policy.coverage_start_date,
        coverage_end_date=policy.coverage_end_date,
        created_at=_ensure_utc(policy.created_at),
        expires_at=_ensure_utc(policy.expires_at),
        status=policy.status,
        coverage=policy.payload,
    )


@router.post(
    "",
    response_model=PolicyResponse,
    status_code=201,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def create_policy(
    body: PolicyCreate, request: Request, db: Session = Depends(get_db)
):
    quote = db.get(Quote, body.quote_id)
    if not quote:
        return _error(request, 404, "not_found", f"Quote {body.quote_id} not found")

    if quote.user_id is not None and body.user_id is not None and str(quote.user_id) != str(body.user_id):
        return _error(request, 404, "not_found", f"Quote {body.quote_id} not found")

    if quote.status != "open":
        return _error(
            request,
            409,
            "quote_not_open",
            f"Quote {body.quote_id} cannot be converted (status: {quote.status})",
        )

    now = datetime.now(timezone.utc)
    if _ensure_utc(quote.expires_at) <= now:
        return _error(request, 400, "quote_expired", f"Quote {body.quote_id} has expired")

    resolved_user_id = body.user_id or (UUID(quote.user_id) if quote.user_id else None)
    coverage_start_date = date.fromisoformat(str(quote.payload["coverage_start_date"]))
    coverage_end_date = date.fromisoformat(str(quote.payload["coverage_end_date"]))
    expires_at = datetime.combine(coverage_end_date, time(23, 59, 59), tzinfo=timezone.utc)

    policy = Policy(
        quote_id=quote.id,
        user_id=resolved_user_id,
        policy_type=quote.quote_type,
        total_premium=quote.total_premium,
        coverage_start_date=coverage_start_date,
        coverage_end_date=coverage_end_date,
        status="active",
        payload=quote.payload,
        created_at=now,
        expires_at=expires_at,
    )
    quote.status = "converted"

    db.add(policy)
    db.commit()
    db.refresh(policy)
    return _to_response(policy)


@router.get("", response_model=list[PolicyResponse])
def list_policies(
    user_id: UUID = Query(...),
    db: Session = Depends(get_db),
):
    policies = db.scalars(
        select(Policy)
        .where(Policy.user_id == user_id)
        .order_by(desc(Policy.created_at))
    ).all()
    return [_to_response(p) for p in policies]


@router.get(
    "/{policy_id}",
    response_model=PolicyResponse,
    responses={404: {"model": ErrorResponse}},
)
def get_policy(policy_id: UUID, request: Request, db: Session = Depends(get_db)):
    policy = db.get(Policy, policy_id)
    if not policy:
        return _error(request, 404, "not_found", f"Policy {policy_id} not found")
    return _to_response(policy)


@router.patch(
    "/{policy_id}/status",
    response_model=PolicyResponse,
    responses={404: {"model": ErrorResponse}},
)
def update_policy_status(
    policy_id: UUID,
    body: PolicyStatusUpdate,
    request: Request,
    db: Session = Depends(get_db),
):
    policy = db.get(Policy, policy_id)
    if not policy:
        return _error(request, 404, "not_found", f"Policy {policy_id} not found")

    policy.status = body.status
    db.commit()
    db.refresh(policy)
    return _to_response(policy)
