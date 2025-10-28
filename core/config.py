"""
Configuration management using Pydantic settings.
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    APP_NAME: str = "Agent Backend API"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    
    # API
    API_PREFIX: str = "/api/v1"
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://postgres:postgres@localhost:5432/agent_db"  # Use .env for actual credentials
    )
    
    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    REDIS_ENABLED: bool = os.getenv("REDIS_ENABLED", "false").lower() == "true"
    
    # CORS
    CORS_ORIGINS: List[str] = ["*"]
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = "logs/app.log"
    
    # Agent
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    
    # Session
    SESSION_TIMEOUT: int = 3600  # seconds
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

