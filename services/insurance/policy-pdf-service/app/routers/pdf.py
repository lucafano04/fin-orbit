from fastapi import APIRouter, Response

from app.schemas.policy import PolicyPdfRequest
from app.services.pdf_generator import generate_policy_pdf

router = APIRouter(tags=["PDF"])


@router.post(
    "/generate",
    response_class=Response,
    responses={
        200: {
            "content": {
                "application/pdf": {
                    "schema": {"type": "string", "format": "binary"}
                }
            },
            "description": "Certificato di polizza in formato PDF",
        }
    },
)
def generate_pdf(body: PolicyPdfRequest):
    """Generate a stateless PDF certificate for the given policy payload."""
    pdf_bytes = generate_policy_pdf(body)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="policy-{body.id}.pdf"'},
    )
