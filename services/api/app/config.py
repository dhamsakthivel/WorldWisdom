from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", "../../.env"), extra="ignore")

    app_env: str = "development"
    app_name: str = "World Wisdom"
    api_public_url: str = "http://localhost:8000"
    web_public_url: str = "http://localhost:3000"
    database_url: str = "postgresql+psycopg://worldwisdom:worldwisdom_dev@localhost:5432/worldwisdom"
    redis_url: str = "redis://localhost:6379/0"
    jwt_secret: str = "dev-only-change-me"
    guest_token_ttl_days: int = 365
    admin_bootstrap_token: str = "dev-admin-token"
    cors_origins: str = "http://localhost:3000,http://localhost:3001,http://localhost:8080"
    rate_limit_per_minute: int = 120
    ai_provider: str = "disabled"
    ai_api_base_url: str = ""
    ai_api_key: str = ""
    ai_chat_model: str = ""
    ai_embedding_model: str = ""
    ai_embedding_dim: int = 384
    sentry_dsn: str = ""
    firebase_project_id: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
