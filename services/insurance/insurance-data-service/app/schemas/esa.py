from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class EsaRiskObject(BaseModel):
    model_config = ConfigDict(from_attributes=True)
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


class EsaCacheUpsert(BaseModel):
    items: list[EsaRiskObject]
    ttl_hours: int = Field(default=24, ge=1, le=25)


class EsaCacheResponse(BaseModel):
    fetched_at: datetime
    expires_at: datetime
    is_stale: bool = Field(examples=[False])
    total: int = Field(examples=[1])
    items: list[EsaRiskObject]