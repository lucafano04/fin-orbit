from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class RiskObject(BaseModel):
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


class RiskListResponse(BaseModel):
    source: str = Field(default="ESA NEOCC", examples=["ESA NEOCC"])
    as_of: datetime = Field(examples=["2026-03-05T17:37:00Z"])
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