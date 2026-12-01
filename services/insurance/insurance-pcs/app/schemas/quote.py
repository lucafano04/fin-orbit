from datetime import date, datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field, model_validator
from uuid import UUID


class EsaQuoteItemRequest(BaseModel):
    designation: str = Field(..., examples=["2008JL3"])
    insurance_type: Literal["exact", "cum"]
    coverage_amount: float = Field(..., gt=0, examples=[100000.0])
    coverage_type: int = Field(..., ge=1, le=3, description="Different coverage (1: Person, 2: Building, 3: Event)")


class EsaQuoteRequest(BaseModel):
    items: list[EsaQuoteItemRequest] = Field(..., min_length=1)


class RangeQuoteRequest(BaseModel):
    start_date: date = Field(description="Start date of the insurance coverage")
    end_date: date = Field(description="End date of the insurance coverage")
    coverage_amount: float = Field(..., gt=0, examples=[100000.0])
    coverage_type: int = Field(..., ge=1, le=3, examples=[1])

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date deve essere maggiore o uguale a start_date")
        return self


# ------ ESA Coverage Response after calculation of the premium -----

class EsaRiskObject(BaseModel):
    designation: str = Field(examples=["65803"])
    name: Optional[str] = Field(default=None, examples=["Didymos"])
    diameter_m: Optional[float] = Field(default=None, examples=[1100.0])
    diameter_estimated: bool = Field(examples=[True])
    vi_max_at: datetime = Field(examples=["1988-10-30T06:42:12Z"])
    impact_probability_max: float = Field(ge=0.0, le=1.0, examples=[0.28064212])
    palermo_scale_max: Optional[float] = Field(default=None, examples=[+6.79])
    torino_scale: Optional[int] = Field(default=None, examples=[10])
    velocity_km_s: Optional[float] = Field(default=None, examples=[9.911])
    years_range: str = Field(examples=["1984-2077"])
    impact_probability_cum: float = Field(ge=0.0, le=1.0, examples=[0.7003451])
    palermo_scale_cum: Optional[float] = Field(default=None, examples=[+7.69])

class EsaCoverageResponseItem(BaseModel):
    insurance_type: Literal["exact", "cum"]
    coverage_amount: float = Field(gt=0, le=55_000_000)
    coverage_type: int = Field(gt=0, le=3, description="Different coverage (1: Person, 2: Building, 3: Event)")
    coverage_start_date: date = Field(description="Start date of the insurance coverage")
    coverage_end_date: date = Field(description="End date of the insurance coverage")
    premium: float = Field()
    object: EsaRiskObject
    

class EsaCoverageResponse(BaseModel):
    total_premium: float
    coverage_start_date: date = Field(description="Start date of the insurance coverage")
    coverage_end_date: date = Field(description="End date of the insurance coverage")
    items: list[EsaCoverageResponseItem] = Field()



# ------ NASA Coverage Response after calculation of the premium -----

class NasaCloseApproachObject(BaseModel):
    neo_id: str = Field(examples=["2101955"])
    name: str = Field(examples=["101955 Bennu (1999 RQ36)"])
    is_potentially_hazardous: bool = Field(examples=[True])
    estimated_diameter_m_min: Optional[float] = Field(default=None, examples=[241.30])
    estimated_diameter_m_max: Optional[float] = Field(default=None, examples=[539.56])
    close_approach_at: datetime = Field(examples=["2049-03-07T19:37:00Z"])
    miss_distance_km: Optional[float] = Field(default=None, examples=[27370848.64])
    miss_distance_lunar: Optional[float] = Field(default=None, examples=[71.17])
    relative_velocity_km_s: Optional[float] = Field(default=None, examples=[4.47])
    orbiting_body: str = Field(default="Earth", examples=["Earth"])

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


# ----------- EsaQuoteResponse and RangeQuoteResponse from quote data service -------------
class QuoteCreate(BaseModel):
    quote_type: Literal["range", "esa"]
    total_premium: float
    coverage: RangeCoverageResponse | EsaCoverageResponse
    user_id: str | None = None
    ttl_minutes: int = 30


class QuoteResponse(BaseModel):
    id: UUID
    user_id: UUID | None = None
    quote_type: Literal["range", "esa"]
    total_premium: float
    created_at: datetime
    expires_at: datetime
    status: Literal["open", "converted", "rejected"]
    coverage: RangeCoverageResponse | EsaCoverageResponse
