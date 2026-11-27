from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class CloseApproachObject(BaseModel):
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


class CloseApproachesResponse(BaseModel):
    source: str = Field(default="NASA NeoWs", examples=["NASA NeoWs"])
    start_date: date = Field(examples=["2026-11-24"])
    end_date: date = Field(examples=["2026-11-24"])
    as_of: datetime = Field(examples=["2026-11-24T10:00:00Z"])
    total: int = Field(examples=[12])
    items: list[CloseApproachObject]


class RateLimitStatusResponse(BaseModel):
    limit: Optional[int] = None
    remaining: Optional[int] = None
    blocked_for_seconds: int = 0


class ErrorDetail(BaseModel):
    code: str = Field(examples=["upstream_error"])
    message: str = Field(examples=["Failed to fetch NASA NeoWs feed"])
    request_id: str = Field(examples=["7c1f0e52-2d0c-4a3e-9b66-0a3f4d6f9a10"])


class ErrorResponse(BaseModel):
    error: ErrorDetail