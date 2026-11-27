from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class EsaCacheUpsert(BaseModel):
    items: list[dict[str, Any]]
    ttl_hours: int = Field(default=24, ge=1, le=25)


class EsaCacheResponse(BaseModel):
    fetched_at: datetime
    expires_at: datetime
    is_stale: bool
    total: int
    items: list[dict[str, Any]]