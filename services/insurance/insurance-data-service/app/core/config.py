from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./insurance_local.db"
    default_cache_ttl_hours: int = 24
    default_quote_ttl_hours: int = 24

    model_config = {"env_prefix": "", "extra": "ignore"}


settings = Settings()