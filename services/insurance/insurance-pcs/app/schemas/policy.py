from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel
from uuid import UUID

from app.schemas.quote import RangeCoverageResponse, EsaCoverageResponse


class PolicyRequest(BaseModel):
    quote_id: UUID


class PolicyCreate(BaseModel):
    quote_id: UUID
    user_id: UUID | None = None


class PolicyResponse(BaseModel):
    id: UUID
    quote_id: UUID
    user_id: UUID | None = None
    policy_type: Literal["range", "esa"]
    total_premium: float
    coverage_start_date: date
    coverage_end_date: date
    created_at: datetime
    expires_at: datetime
    status: Literal["active", "expired", "cancelled"]
    coverage: RangeCoverageResponse | EsaCoverageResponse
