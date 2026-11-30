from datetime import datetime, date
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, Field
from app.schemas.nasa import NasaCloseApproachObject
from app.schemas.esa import EsaRiskObject



# --- Range Coverage Response after calculation of the premium -----
class EsaCoverageResponseItem(BaseModel):
    insurance_type: Literal["exact", "cum"]
    coverage_amount: float = Field(gt=0, le=55_000_000)
    coverage_type: int = Field(gt=0, le=3, description="Different coverage (1: Person, 2: Building, 3: Event)")
    premium: float = Field()
    object: EsaRiskObject
    

class EsaCoverageResponse(BaseModel):
    total_premium: float
    items: list[EsaCoverageResponseItem] = Field()


class NasaCoverageResponseItem(BaseModel):
    insurance_type: Literal["range"]
    # coverage_amount: float = Field(gt=0, le=55_000_000)
    # coverage_type: int = Field(gt=0, le=3, description="Different coverage (1: Person, 2: Building, 3: Event)")
    premium: float = Field()
    object: NasaCloseApproachObject


class RangeCoverageResponse(BaseModel):
    total_premium: float
    coverage_amount: float = Field(gt=0, le=55_000_000)
    coverage_type: int = Field(gt=0, le=3, description="Different coverage (1: Person, 2: Building, 3: Event)")
    coverage_start_date: date = Field(description="Start date of the insurance coverage")
    coverage_end_date: date = Field(description="End date of the insurance coverage")
    duration_days: int = Field(gt=0, le=7, description="Duration of the insurance coverage in days. Maximum 7 days.")
    nasa_items: list[NasaCoverageResponseItem] = Field()
    esa_items: list[EsaCoverageResponseItem] = Field()


# --- Quotes ---
class QuoteCreate(BaseModel):
    quote_type: Literal["range", "esa"]
    total_premium: float
    coverage: RangeCoverageResponse | EsaCoverageResponse
    user_id: UUID | None = None
    ttl_minutes: int = 30


class QuoteResponse(BaseModel):
    id: UUID
    user_id: UUID | None = None
    quote_type: Literal["esa", "range"]
    total_premium: float
    created_at: datetime
    expires_at: datetime
    status: Literal["open", "converted", "rejected"]
    coverage: RangeCoverageResponse | EsaCoverageResponse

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