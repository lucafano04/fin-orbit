from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class FindOrCreateUserRequest(BaseModel):
    provider: str
    provider_user_id: str
    display_name: str
    username: Optional[str] = None
    avatar_url: Optional[str] = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    display_name: str
    username: Optional[str] = None
    avatar_url: Optional[str] = None
    created_at: datetime