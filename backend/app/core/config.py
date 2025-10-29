"""
Configuration settings for the Smart Travel Planner application
"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/travel"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_DB: str = "travel"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    
    # Groq API
    GROQ_API_KEY: str
    
    # FastAPI
    SECRET_KEY: str = "smart-travel-planner-secret-key-2024"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"
    
    # Application
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    
    # File Storage
    PDF_STORAGE_PATH: str = "./storage/pdfs"
    UPLOAD_PATH: str = "./storage/uploads"
    MAX_FILE_SIZE: int = 10485760  # 10MB
    
    class Config:
        env_file = "../.env"
        case_sensitive = True


# Create settings instance
settings = Settings()
