from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class RiskObject(BaseModel):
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


class RiskListResponse(BaseModel):
    source: str = Field(default="ESA NEOCC", examples=["ESA NEOCC"])
    as_of: datetime #= Field(examples=["2026-03-05T17:37:00Z"])
    total: int = Field(examples=[1650])
    limit: Optional[int] = Field(default=None, examples=[20])
    offset: int = Field(default=0, examples=[0])
    items: list[RiskObject]


class ErrorDetail(BaseModel):
    code: str = Field(examples=["upstream_error"])
    message: str = Field(examples=["Failed to fetch ESA NEO risk list"])
    request_id: str = Field(examples=["7c1f0e52-2d0c-4a3e-9b66-0a3f4d6f9a10"])


class ErrorResponse(BaseModel):
    error: ErrorDetail