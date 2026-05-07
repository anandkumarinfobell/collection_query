from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    """
    Application settings loaded from environment variables or .env file.
    Uses Pydantic v2 SettingsConfigDict.
    """
    PROJECT_NAME: str 
    MONGODB_URL: str 
    DATABASE_NAME: str 

    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "app.log"
    LOG_ROTATION_SIZE: int = 5 * 1024 * 1024  # 5MB
    LOG_BACKUP_COUNT: int = 5

    model_config = SettingsConfigDict(
        case_sensitive=True,
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
