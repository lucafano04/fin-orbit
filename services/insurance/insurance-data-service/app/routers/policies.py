import base64
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, Query, Request, Response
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
        user_id=policy.user_id,
        quote_id=policy.quote_id,
        status=policy.status,
        premium_amount=policy.premium_amount,
        coverage_amount=policy.coverage_amount,
        term_months=policy.term_months,
        has_pdf=policy.pdf_bytes is not None,
        created_at=_ensure_utc(policy.created_at),
        signed_at=_ensure_utc(policy.signed_at),
    )


@router.post(
    "",
    response_model=PolicyResponse,
    status_code=201,
    responses={400: {"model": ErrorResponse}, 404: {"model": ErrorResponse}},
)
def create_policy(
    body: PolicyCreate, request: Request, db: Session = Depends(get_db)
):
    if not db.get(Quote, body.quote_id):
        return _error(request, 404, "not_found", f"Quote {body.quote_id} not found")

    pdf_bytes = None
    if body.pdf_base64:
        try:
            pdf_bytes = base64.b64decode(body.pdf_base64, validate=True)
        except Exception:
            return _error(request, 400, "invalid_pdf", "pdf_base64 is not valid base64")

    policy = Policy(
        user_id=body.user_id,
        quote_id=body.quote_id,
        status="pending_signature",
        premium_amount=body.premium_amount,
        coverage_amount=body.coverage_amount,
        term_months=body.term_months,
        pdf_bytes=pdf_bytes,
    )
    db.add(policy)
    db.commit()
    db.refresh(policy)
    return _to_response(policy)


@router.get("", response_model=list[PolicyResponse])
def list_policies(
    user_id: str = Query(..., min_length=1),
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
def get_policy(policy_id: str, request: Request, db: Session = Depends(get_db)):
    policy = db.get(Policy, policy_id)
    if not policy:
        return _error(request, 404, "not_found", f"Policy {policy_id} not found")
    return _to_response(policy)


@router.get(
    "/{policy_id}/pdf",
    responses={
        200: {"content": {"application/pdf": {}}},
        404: {"model": ErrorResponse},
    },
)
def get_policy_pdf(policy_id: str, request: Request, db: Session = Depends(get_db)):
    policy = db.get(Policy, policy_id)
    if not policy or not policy.pdf_bytes:
        return _error(request, 404, "not_found", f"PDF for policy {policy_id} not found")

    return Response(
        content=policy.pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="policy-{policy.id}.pdf"'},
    )


@router.patch(
    "/{policy_id}/status",
    response_model=PolicyResponse,
    responses={404: {"model": ErrorResponse}},
)
def update_policy_status(
    policy_id: str,
    body: PolicyStatusUpdate,
    request: Request,
    db: Session = Depends(get_db),
):
    policy = db.get(Policy, policy_id)
    if not policy:
        return _error(request, 404, "not_found", f"Policy {policy_id} not found")

    policy.status = body.status
    if body.status == "signed" and policy.signed_at is None:
        policy.signed_at = datetime.now(timezone.utc)
        # !!!
        db.commit()
        db.refresh(policy)
    return _to_response(policy)