import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_ID: str = os.getenv("PROJECT_ID", "buildingandexploring")
    REGION: str = os.getenv("REGION", "asia-south1")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    PORT: int = int(os.getenv("PORT", "8080"))
    APP_ENV: str = os.getenv("APP_ENV", "development")
    MOCK_GEMINI_IF_NO_CREDS: bool = True

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
