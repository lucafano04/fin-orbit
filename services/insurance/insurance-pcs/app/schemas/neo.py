from datetime import date, datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field

# ----- ESA NEOs -----

class EsaRiskObject(BaseModel):
    designation: str = Field(examples=["65803"])
    name: Optional[str] = Field(default=None, examples=["Didymos"])
    diameter_m: Optional[float] = Field(default=None, examples=[1100.0])
    diameter_estimated: bool = Field(examples=[True])
    vi_max_at: datetime = Field(examples=["1988-10-30T06:42:12Z"])
    impact_probability_max: float = Field(ge=0.0, le=1.0, examples=[0.28064212])
    palermo_scale_max: Optional[float] = Field(default=None, examples=[+6.79])
    torino_scale: Optional[int] = Field(default=None, examples=[9.911])
    velocity_km_s: Optional[float] = Field(default=None, examples=[12.68])
    years_range: str = Field(examples=["1984-2077"])
    impact_probability_cum: float = Field(ge=0.0, le=1.0, examples=[0.7003451])
    palermo_scale_cum: Optional[float] = Field(default=None, examples=[+7.69])


class EsaRiskResponse(BaseModel):
    source: Literal["cache", "esa-api"]
    stale: bool = Field(examples=[False])
    fetched_at: datetime
    expires_at: Optional[datetime] = None
    total: int = Field(examples=[1])
    items: list[EsaRiskObject]


# ----- NASA NEOs -----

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


class NasaCloseApproachesResponse(BaseModel):
    source: Literal["cache", "nasa-api"]
    stale: bool = Field(examples=[False])
    retry_after: int | None = None
    start_date: date = Field(examples=["2049-03-03"])
    end_date: date = Field(examples=["2049-03-07"])
    fetched_at: datetime
    expires_at: Optional[datetime] = None
    total: int
    items: list[NasaCloseApproachObject]