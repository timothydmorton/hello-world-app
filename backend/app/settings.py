"""Application settings configuration using Pydantic Settings."""

from functools import lru_cache
from typing import Any

from pydantic import AnyUrl, Field, HttpUrl, field_validator, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with validation and type conversion.
    
    Environment variables are loaded in the following precedence:
    1. Environment variables (highest priority)
    2. .env file
    3. Default values (lowest priority)
    
    All environment variables are automatically converted to the correct types
    and validated according to the field definitions below.
    """
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    
    # Database Configuration
    database_url: AnyUrl | str = Field(
        default="sqlite+aiosqlite:///./app.db",
        description="Database connection URL. Supports SQLite, PostgreSQL, etc."
    )
    
    # CORS Configuration - use string field and convert in computed field
    cors_origins_str: str = Field(
        default="http://localhost:3000",
        description="Comma-separated list of allowed CORS origins.",
        alias="CORS_ORIGINS"
    )
    cors_allow_credentials: bool = Field(
        default=False,
        description="Whether to allow credentials in CORS requests."
    )
    cors_allow_methods: list[str] = Field(
        default=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        description="List of allowed HTTP methods for CORS."
    )
    cors_allow_headers: list[str] = Field(
        default=["*"],
        description="List of allowed headers for CORS."
    )
    
    # Application Configuration
    app_name: str = Field(
        default="Hello World API",
        description="Application name used in FastAPI title and documentation."
    )
    debug: bool = Field(
        default=False,
        description="Enable debug mode for development."
    )
    
    @computed_field
    @property
    def cors_origins(self) -> list[HttpUrl]:
        """Parse comma-separated CORS origins from environment variable."""
        if isinstance(self.cors_origins_str, str):
            # Split by comma and strip whitespace, then convert to HttpUrl
            origins = [origin.strip() for origin in self.cors_origins_str.split(',') if origin.strip()]
            return [HttpUrl(origin) for origin in origins]
        return []


@lru_cache()
def get_settings() -> Settings:
    """Get application settings with caching.
    
    Settings are loaded once and cached for the lifetime of the application.
    This ensures consistent configuration and improves performance.
    
    Returns:
        Settings: Validated application settings
        
    Raises:
        ValidationError: If any required settings are invalid or missing
    """
    return Settings()