from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


# --- Quotes ---
class QuoteCreate(BaseModel):
    coverage_amount: float = Field(..., gt=0)
    term_months: int = Field(..., ge=1, le=120)
    risk_score: float = Field(..., ge=0)
    premium_amount: float = Field(..., gt=0)
    currency: str = Field(default="EUR", min_length=3, max_length=3)
    neo_snapshot_ref: str | None = None
    ttl_hours: int = Field(default=24, ge=1, le=168)


class QuoteResponse(BaseModel):
    id: str
    coverage_amount: float
    term_months: int
    risk_score: float
    premium_amount: float
    currency: str
    neo_snapshot_ref: str | None
    created_at: datetime
    expires_at: datetime
    is_expired: bool


# --- Policies ---
class PolicyCreate(BaseModel):
    user_id: str = Field(..., min_length=1)
    quote_id: str
    premium_amount: float = Field(..., gt=0)
    coverage_amount: float = Field(..., gt=0)
    term_months: int = Field(..., ge=1, le=120)
    pdf_base64: str | None = None


class PolicyStatusUpdate(BaseModel):
    status: Literal["pending_signature", "signed"]


class PolicyResponse(BaseModel):
    id: str
    user_id: str
    quote_id: str
    status: str
    premium_amount: float
    coverage_amount: float
    term_months: int
    has_pdf: bool
    created_at: datetime
    signed_at: datetime | None