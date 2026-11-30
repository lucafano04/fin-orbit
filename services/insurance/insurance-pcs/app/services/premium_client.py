from typing import Any
import httpx2

from app.core.config import settings
from app.schemas.quote import EsaQuoteRequest, RangeQuoteRequest, RangeCoverageResponse, EsaCoverageResponse


class PremiumValidationError(Exception):
    def __init__(self, error_code: str, detail: Any, status_code: int = 400):
        self.error_code = error_code
        self.detail = detail
        self.status_code = status_code
        super().__init__(str(detail))


class PremiumServiceError(Exception):
    pass


async def _post(path: str, payload: dict[str, Any], request_id: str) -> dict[str, Any]:
    async with httpx2.AsyncClient(timeout=settings.http_timeout_seconds) as client:
        try:
            resp = await client.post(
                f"{settings.premium_service_url}{path}",
                json=payload,
                headers={"X-Request-Id": request_id},
            )
        except httpx2.HTTPError as exc:
            raise PremiumServiceError(f"Premium service unreachable: {exc},{settings.premium_service_url}{path}") from exc

    if resp.status_code in (400, 422):
        data = resp.json()
        raise PremiumValidationError(
            error_code=data.get("error_code", "validation_error"),
            detail=data.get("detail", data),
            status_code=resp.status_code,
        )
    if resp.status_code >= 400:
        raise PremiumServiceError(f"Premium service error ({resp.status_code})")

    return resp.json()




async def calculate_esa(payload: EsaQuoteRequest, request_id: str) -> EsaCoverageResponse:
    return await _post("/calculate-esa", payload, request_id)


async def calculate_nasa(payload: RangeQuoteRequest, request_id: str) -> RangeCoverageResponse:
    return await _post("/calculate-nasa", payload, request_id)