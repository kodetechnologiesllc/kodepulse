from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./kodepulse.db"
    OPENAI_API_KEY: str = ""
    MESSAGING_API_KEY: str = ""

    class Config:
        env_file = ".env"

settings = Settings()