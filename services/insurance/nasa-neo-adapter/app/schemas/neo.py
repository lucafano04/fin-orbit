from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class CloseApproachObject(BaseModel):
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


class CloseApproachesResponse(BaseModel):
    source: str = Field(default="NASA NeoWs", examples=["NASA NeoWs"])
    start_date: date = Field(examples=["2049-03-03"])
    end_date: date = Field(examples=["2049-03-07"])
    as_of: datetime #= Field(examples=["2026-11-24T10:00:00Z"])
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