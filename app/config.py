"""Application configuration."""
import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """App settings loaded from environment."""

    app_name: str = "HRMS Lite API"
    debug: bool = False
    database_url: str = "sqlite:///./hrms.db"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
