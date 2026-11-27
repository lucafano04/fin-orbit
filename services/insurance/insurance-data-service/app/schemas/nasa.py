from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, Field

class NasaCacheUpsert(BaseModel):
    start_date: date
    end_date: date
    items: list[dict[str, Any]]
    ttl_hours: int = Field(default=24, ge=1, le=168)


class NasaCacheResponse(BaseModel):
    start_date: date
    end_date: date
    fetched_at: datetime
    expires_at: datetime
    is_stale: bool
    total: int
    items: list[dict[str, Any]]