import os
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_SECRET = "change-me-in-production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str = "sqlite:///./kodepulse.db"
    SECRET_KEY: str = DEFAULT_SECRET
    OPENAI_API_KEY: str = ""
    MESSAGING_API_KEY: str = ""
    WEBHOOK_SECRET: str = ""
    PUBLIC_BASE_URL: str = ""

    @property
    def is_production(self) -> bool:
        return bool(os.getenv("RENDER"))

    @property
    def database_url(self) -> str:
        url = self.DATABASE_URL
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql://", 1)
        return url


settings = Settings()

if settings.is_production and settings.SECRET_KEY == DEFAULT_SECRET:
    raise RuntimeError("Set a real SECRET_KEY environment variable on Render before deploying.")
