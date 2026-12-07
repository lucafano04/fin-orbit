from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    data_service_url: str = "http://localhost:8102"
    esa_adapter_url: str = "http://localhost:8101"
    nasa_adapter_url: str = "http://localhost:8105"
    premium_service_url: str = "http://localhost:8103"
    policy_pdf_service_url: str = "http://localhost:8104"
    http_timeout_seconds: float = 15.0
    cache_ttl_hours: int = 24
    auth_service_url: str = "http://auth-service:8001"

    model_config = {"env_prefix": "", "extra": "ignore"}


settings = Settings()