from fastapi import APIRouter

from app.schemas.premium import (
    EsaCoverage,
    NasaCoverage,
    EsaCoverageResponse,
    NasaCoverageResponse,
)
from app.services import calculator
from app.schemas.exceptions import ErrorResponse  # adatta il path al tuo file delle eccezioni

router = APIRouter(
    tags=["Premium"],
    responses={
        400: {
            "model": ErrorResponse,
            "description": "Validation error or policy error",
            "content": {
                "application/json": {
                    "examples": {
                        "past_date": {
                            "summary": "impact date is in the past",
                            "value": {
                                "error_code": "PAST_DATE_ERROR",
                                "detail": "65803: date 1988-10-30 06:42:12+00:00 is in the past",
                            },
                        },
                        "insurance_type": {
                            "summary": "insurance type not valid",
                            "value": {
                                "error_code": "INSURANCE_TYPE_ERROR",
                                "detail": "Insurance type not valid.",
                            },
                        },
                    }
                }
            },
        }
    },
)


@router.post("/calculate-esa", response_model=EsaCoverageResponse)
def calculate_esa(body: EsaCoverage):
    """
    Calculate the insurance for the given ESA coverage request.
    """
    return calculator.compute_esa_total_premium(body)


@router.post("/calculate-nasa", response_model=NasaCoverageResponse)
def calculate_nasa(body: NasaCoverage):
    """
    Calculate the insurance for the given NASA coverage request.
    """
    return calculator.compute_nasa_total_premium(body)