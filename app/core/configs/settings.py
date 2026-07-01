import logging
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    APP_NAME: str = "TravelTest"    
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost/db"
    REDIS_URL: str = "redis://localhost:6379/0"
    API_PORT: int = 8080
    JWT_SECRET_KEY: str = "very-secret-key"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()