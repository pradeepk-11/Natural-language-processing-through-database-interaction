"""Application configuration management."""

from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # MongoDB Configuration
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_database: str = "nlp_db"
    mongodb_timeout: int = 30

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_log_level: str = "info"
    environment: str = "development"
    debug: bool = True

    # LLM Configuration
    llm_provider: str = "openai"  # Options: openai, anthropic
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4"
    anthropic_api_key: Optional[str] = None
    anthropic_model: str = "claude-2"

    # Query Execution Configuration
    query_timeout: int = 30
    result_limit: int = 10000
    cache_ttl: int = 3600

    # Security Configuration
    enable_authentication: bool = False
    api_key_secret: str = "your-secret-key-here"
    jwt_secret: str = "your-jwt-secret-here"
    enable_rate_limiting: bool = True
    rate_limit_per_minute: int = 100

    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Create singleton settings instance
settings = Settings()
