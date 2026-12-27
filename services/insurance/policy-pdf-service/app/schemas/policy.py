from datetime import date, datetime
from typing import Literal, Optional
from uuid import UUID
from pydantic import BaseModel, Field


class PersonDetails(BaseModel):
    first_name: str
    last_name: str
    birth_place: str
    birth_date: date
    tax_code: Optional[str] = None


class BuildingDetails(BaseModel):
    address: str
    city: Optional[str] = None
    postal_code: Optional[str] = None


class EventDetails(BaseModel):
    event_name: str
    location: Optional[str] = None
    event_date: Optional[date] = None


InsuredSubject = PersonDetails | BuildingDetails | EventDetails


class EsaRiskObject(BaseModel):
    designation: str
    name: Optional[str] = None
    diameter_m: Optional[float] = None
    diameter_estimated: bool
    vi_max_at: datetime
    impact_probability_max: float = Field(ge=0.0, le=1.0)
    palermo_scale_max: Optional[float] = None
    torino_scale: Optional[int] = None
    velocity_km_s: Optional[float] = None
    years_range: str
    impact_probability_cum: float = Field(ge=0.0, le=1.0)
    palermo_scale_cum: Optional[float] = None


class EsaCoverageResponseItem(BaseModel):
    insurance_type: Literal["exact", "cum"]
    coverage_amount: float
    coverage_type: int
    coverage_start_date: date
    coverage_end_date: date
    premium: float
    insured_subject: Optional[InsuredSubject] = None
    object: EsaRiskObject


class EsaCoverageResponse(BaseModel):
    total_premium: float
    coverage_start_date: date
    coverage_end_date: date
    items: list[EsaCoverageResponseItem]


class NasaCloseApproachObject(BaseModel):
    neo_id: str
    name: str
    is_potentially_hazardous: bool
    estimated_diameter_m_min: Optional[float] = None
    estimated_diameter_m_max: Optional[float] = None
    close_approach_at: datetime
    miss_distance_km: Optional[float] = None
    miss_distance_lunar: Optional[float] = None
    relative_velocity_km_s: Optional[float] = None
    orbiting_body: str = "Earth"


class NasaCoverageResponseItem(BaseModel):
    insurance_type: Literal["range"]
    premium: float
    object: NasaCloseApproachObject


class RangeCoverageResponse(BaseModel):
    total_premium: float
    coverage_amount: float
    coverage_type: int
    coverage_start_date: date
    coverage_end_date: date
    duration_days: int
    insured_subject: Optional[InsuredSubject] = None
    nasa_items: list[NasaCoverageResponseItem]
    esa_items: list[EsaCoverageResponseItem]


class PolicyPdfRequest(BaseModel):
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
