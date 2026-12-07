"""HTTP client for stateless policy-pdf-service."""
from __future__ import annotations

from typing import Any
import httpx2

from app.core.config import settings


class PdfServiceError(Exception):
    pass


async def generate_policy_pdf(policy: dict[str, Any], request_id: str) -> bytes:
    """Call POST /generate on policy-pdf-service and return raw PDF bytes."""
    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.post(
                f"{settings.policy_pdf_service_url}/generate",
                json=policy,
                headers={"X-Request-Id": request_id},
            )
        except httpx2.HTTPError as exc:
            raise PdfServiceError(f"Policy PDF service unreachable: {exc}") from exc

    if resp.status_code >= 400:
        raise PdfServiceError(f"Policy PDF service error ({resp.status_code})")

    return resp.content
