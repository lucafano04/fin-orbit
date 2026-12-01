from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Request

from app.dependencies.auth import require_current_user_id
from app.schemas.error import ErrorResponse
from app.schemas.policy import PolicyCreate, PolicyRequest, PolicyResponse
from app.services import data_service_client

router = APIRouter(
    prefix="/policies",
    tags=["Policies"],
    responses={
        400: {"model": ErrorResponse, "description": "Invalid or expired quote"},
        401: {"description": "Missing or invalid Bearer token"},
        404: {"model": ErrorResponse, "description": "Quote not found"},
        409: {"model": ErrorResponse, "description": "Quote already converted or rejected"},
        422: {"description": "Data service validation error"},
        502: {"model": ErrorResponse, "description": "Data service error"},
        503: {"description": "auth-service unavailable"},
    },
)


@router.post("", response_model=PolicyResponse, status_code=201)
async def create_policy(
    body: PolicyRequest,
    request: Request,
    user_id: str = Depends(require_current_user_id),
):
    request_id = request.headers.get("X-Request-Id", str(uuid4()))
    payload = PolicyCreate(quote_id=body.quote_id, user_id=UUID(user_id))
    return await data_service_client.create_policy(
        payload,
        request_id=request_id,
        user_id=user_id,
    )
