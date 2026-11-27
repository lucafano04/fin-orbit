from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class UserResponse(BaseModel):
    id: UUID
    display_name: str
    username: Optional[str] = None
    avatar_url: Optional[str] = None
    created_at: datetime

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "display_name": "Samantha Cristoforetti",
                "username": "ESAsamanthaCristoforetti",
                "avatar_url": "https://t.me/i/userpic/320/example.jpg",
                "created_at": "2026-11-22T18:30:00Z",
            }
        }
    }


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class ErrorResponse(BaseModel):
    detail: str


class TelegramAuthPayload(BaseModel):
    id_token: str = Field(
        ...,
        min_length=10,
        description="OIDC ID Token (JWT) signed by Telegram and returned by the Telegram Login Widget.",
        examples=[
            "eyJhbGciOiJSUzI1NiIsImtpZCI6ImFiYzEyMyJ9.eyJzdWIiOiI0MDExNTk5NDE3NDY2OTUwODIyIiwiYXVkIjoiMTcxMDk5NjE4NyIsImlzcyI6Imh0dHBzOi8vb2F1dGgudGVsZWdyYW0ub3JnIn0.signature"
        ],
    )