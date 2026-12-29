from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import JSONResponse

from app.dependencies.auth import require_current_user_id
from app.schemas.error import ErrorResponse
from app.schemas.policy import PolicyCreate, PolicyRequest, PolicyResponse
from app.services import data_service_client, pdf_client

router = APIRouter(
    prefix="/policies",
    tags=["Policies"],
    responses={
        400: {"model": ErrorResponse, "description": "Invalid or expired quote"},
        401: {"description": "Missing or invalid Bearer token"},
        404: {"model": ErrorResponse, "description": "Quote or policy not found"},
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


@router.get("", response_model=list[PolicyResponse])
async def list_policies(
    request: Request,
    user_id: str = Depends(require_current_user_id),
):
    request_id = request.headers.get("X-Request-Id", str(uuid4()))
    return await data_service_client.list_policies(
        user_id=user_id,
        request_id=request_id,
    )


@router.get(
    "/{policy_id}",
    response_model=PolicyResponse,
    responses={404: {"model": ErrorResponse, "description": "Policy not found"}},
)
async def get_policy(
    policy_id: UUID,
    request: Request,
    user_id: str = Depends(require_current_user_id),
):
    request_id = request.headers.get("X-Request-Id", str(uuid4()))
    policy = await data_service_client.get_policy(
        str(policy_id),
        request_id=request_id,
        user_id=user_id,
    )
    if policy is None or str(policy.get("user_id") or "") != str(user_id):
        return JSONResponse(
            status_code=404,
            content={
                "error": {
                    "code": "not_found",
                    "message": f"Policy {policy_id} not found",
                    "request_id": request_id,
                }
            },
        )
    return policy


@router.get(
    "/{policy_id}/pdf",
    responses={
        200: {"content": {"application/pdf": {}}, "description": "Policy PDF certificate"},
        404: {"model": ErrorResponse, "description": "Policy not found"},
    },
)
async def get_policy_pdf(
    policy_id: UUID,
    request: Request,
    user_id: str = Depends(require_current_user_id),
):
    request_id = request.headers.get("X-Request-Id", str(uuid4()))
    policy = await data_service_client.get_policy(
        str(policy_id),
        request_id=request_id,
        user_id=user_id,
    )
    if policy is None or str(policy.get("user_id") or "") != str(user_id):
        return JSONResponse(
            status_code=404,
            content={
                "error": {
                    "code": "not_found",
                    "message": f"Policy {policy_id} not found",
                    "request_id": request_id,
                }
            },
        )
    pdf_bytes = await pdf_client.generate_policy_pdf(policy, request_id=request_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="policy-{policy_id}.pdf"'},
    )
