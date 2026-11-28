from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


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


class NasaCacheUpsert(BaseModel):
    start_date: date
    end_date: date
    items: list[NasaCloseApproachObject]
    ttl_hours: int = Field(default=24, ge=1, le=168)


class NasaCacheResponse(BaseModel):
    start_date: date = Field(examples=["2049-03-03"])
    end_date: date = Field(examples=["2049-03-07"])
    fetched_at: datetime
    expires_at: datetime
    is_stale: bool = Field(examples=[False])
    total: int = Field(examples=[1])
    items: list[NasaCloseApproachObject]