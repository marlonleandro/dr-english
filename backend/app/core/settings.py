from functools import lru_cache
from urllib.parse import quote_plus

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    azure_openai_api_key: str | None = None
    azure_openai_api_version: str = "2024-10-21"
    azure_openai_endpoint: str | None = None
    azure_openai_deployment_name: str = "dr-english-main"
    azure_openai_model: str = "gpt-4o"
    azure_openai_realtime_deployment_name: str | None = None
    azure_openai_transcription_deployment_name: str | None = None
    azure_openai_tts_deployment_name: str | None = None
    azure_openai_image_deployment_name: str | None = None
    azure_openai_timeout_seconds: float = 60.0
    azure_openai_max_retries: int = 2
    jwt_secret_key: str = "change_me_in_production"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_minutes: int = 10080
    api_port: int = 3333
    environment: str = "development"
    cors_origins: str = "http://localhost:8081,http://localhost:19006"
    database_host: str = "localhost"
    database_port: int = 5432
    database_name: str = "drenglish_db"
    database_user: str = "drenglish_user"
    database_password: str = "replace_me"
    database_pool_min_size: int = 1
    database_pool_max_size: int = 5

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def database_url(self) -> str:
        user = quote_plus(self.database_user)
        password = quote_plus(self.database_password)
        return (
            f"postgresql+psycopg://{user}:{password}"
            f"@{self.database_host}:{self.database_port}/{self.database_name}"
        )

    @property
    def azure_openai_is_configured(self) -> bool:
        return bool(self.azure_openai_api_key and self.azure_openai_endpoint)

    @property
    def realtime_deployment(self) -> str:
        return self.azure_openai_realtime_deployment_name or self.azure_openai_deployment_name

    @property
    def transcription_deployment(self) -> str:
        return self.azure_openai_transcription_deployment_name or self.azure_openai_deployment_name

    @property
    def tts_deployment(self) -> str:
        return self.azure_openai_tts_deployment_name or self.azure_openai_deployment_name

    @property
    def image_deployment(self) -> str:
        return self.azure_openai_image_deployment_name or self.azure_openai_deployment_name


@lru_cache
def get_settings() -> Settings:
    return Settings()
