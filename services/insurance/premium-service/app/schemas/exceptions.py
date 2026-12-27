from pydantic import BaseModel


# 1. Schema solo per Swagger
class ErrorResponse(BaseModel):
    error_code: str
    detail: str


# 2. Eccezione base (eredita da Exception, NON da BaseModel)
class PolicyError(Exception):
    def __init__(self, detail: str, error_code: str = "POLICY_ERROR", status_code: int = 400):
        self.detail = detail
        self.error_code = error_code
        self.status_code = status_code
        super().__init__(detail)


# 3. Le tue due eccezioni (ereditano da PolicyError)
class InsuranceTypeError(PolicyError):
    def __init__(self, detail: str):
        super().__init__(
            detail=detail,
            error_code="INSURANCE_TYPE_ERROR",
            status_code=400,
        )


class PastDateError(PolicyError):
    def __init__(self, detail: str):
        super().__init__(
            detail=detail,
            error_code="PAST_DATE_ERROR",
            status_code=400,
        )