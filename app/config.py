from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./kodepulse.db"
    SECRET_KEY: str = "change-me-in-production"
    OPENAI_API_KEY: str = ""
    MESSAGING_API_KEY: str = ""

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()