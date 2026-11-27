from datetime import date, datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field

# ----- ESA NEOs -----

class EsaRiskObject(BaseModel):
    designation: str = Field(examples=["2023VD3"])
    name: Optional[str] = Field(default=None, examples=["Bennu"])
    diameter_m: Optional[float] = Field(default=None, examples=[14.0])
    diameter_estimated: bool = Field(examples=[True])
    vi_max_at: datetime = Field(examples=["2034-11-08T17:08:00Z"])
    impact_probability_max: float = Field(ge=0.0, le=1.0, examples=[0.00235])
    palermo_scale_max: Optional[float] = Field(default=None, examples=[-2.67])
    torino_scale: Optional[int] = Field(default=None, examples=[0])
    velocity_km_s: Optional[float] = Field(default=None, examples=[21.01])
    years_range: str = Field(examples=["2034-2039"])
    impact_probability_cum: float = Field(ge=0.0, le=1.0, examples=[0.00235])
    palermo_scale_cum: Optional[float] = Field(default=None, examples=[-2.67])


class EsaRiskResponse(BaseModel):
    source: Literal["cache", "esa-api"]
    stale: bool
    fetched_at: datetime
    expires_at: Optional[datetime] = None
    total: int
    items: list[EsaRiskObject]


# ----- NASA NEOs -----

class NasaCloseApproachObject(BaseModel):
    neo_id: str = Field(examples=["3542519"])
    name: str = Field(examples=["(2010 PK9)"])
    is_potentially_hazardous: bool = Field(examples=[True])
    estimated_diameter_m_min: Optional[float] = Field(default=None, examples=[110.8])
    estimated_diameter_m_max: Optional[float] = Field(default=None, examples=[247.7])
    close_approach_at: datetime = Field(examples=["2026-11-24T14:22:00Z"])
    miss_distance_km: Optional[float] = Field(default=None, examples=[4120500.5])
    miss_distance_lunar: Optional[float] = Field(default=None, examples=[10.719])
    relative_velocity_km_s: Optional[float] = Field(default=None, examples=[15.09])
    orbiting_body: str = Field(default="Earth", examples=["Earth"])


class NasaCloseApproachesResponse(BaseModel):
    source: Literal["cache", "nasa-api"]
    stale: bool
    retry_after: int | None = None
    start_date: date
    end_date: date
    fetched_at: datetime
    expires_at: Optional[datetime] = None
    total: int
    items: list[NasaCloseApproachObject]