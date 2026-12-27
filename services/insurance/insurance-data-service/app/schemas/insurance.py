from datetime import datetime, date
from typing import Literal, Optional
from uuid import UUID
from pydantic import BaseModel, Field
from app.schemas.nasa import NasaCloseApproachObject
from app.schemas.esa import EsaRiskObject


class PersonDetails(BaseModel):
    first_name: str = Field(..., min_length=1)
    last_name: str = Field(..., min_length=1)
    birth_place: str = Field(..., min_length=1)
    birth_date: date
    tax_code: Optional[str] = None


class BuildingDetails(BaseModel):
    address: str = Field(..., min_length=1)
    city: Optional[str] = None
    postal_code: Optional[str] = None


class EventDetails(BaseModel):
    event_name: str = Field(..., min_length=1)
    location: Optional[str] = None
    event_date: Optional[date] = None


InsuredSubject = PersonDetails | BuildingDetails | EventDetails



# --- Range Coverage Response after calculation of the premium -----
class EsaCoverageResponseItem(BaseModel):
    insurance_type: Literal["exact", "cum"]
    coverage_amount: float = Field(gt=0, le=55_000_000)
    coverage_type: int = Field(gt=0, le=3, description="Different coverage (1: Person, 2: Building, 3: Event)")
    coverage_start_date: date = Field(description="Start date of the insurance coverage")
    coverage_end_date: date = Field(description="End date of the insurance coverage")
    premium: float = Field()
    insured_subject: Optional[InsuredSubject] = None
    object: EsaRiskObject
    

class EsaCoverageResponse(BaseModel):
    total_premium: float
    coverage_start_date: date = Field(description="Start date of the insurance coverage")
    coverage_end_date: date = Field(description="End date of the insurance coverage")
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
    insured_subject: Optional[InsuredSubject] = None
    nasa_items: list[NasaCoverageResponseItem] = Field()
    esa_items: list[EsaCoverageResponseItem] = Field()


# --- Quotes ---
class QuoteCreate(BaseModel):
    quote_type: Literal["range", "esa"]
    total_premium: float
    coverage: RangeCoverageResponse | EsaCoverageResponse
    user_id: UUID | None = None
    ttl_minutes: int = Field(default=30, gt=0)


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
    quote_id: UUID
    user_id: UUID | None = None


class PolicyStatusUpdate(BaseModel):
    status: Literal["active", "expired", "cancelled"]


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