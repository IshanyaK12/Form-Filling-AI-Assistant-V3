"""Configuration management for the application."""
import os
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "AI-Powered Form Filling Assistant"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # Server
    HOST: str = os.getenv("API_HOST", "0.0.0.0")
    PORT: int = int(os.getenv("API_PORT", "8000"))

    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://admin:password@db:5432/form_filling"
    )
    DATABASE_POOL_SIZE: int = int(os.getenv("DATABASE_POOL_SIZE", "10"))
    DATABASE_MAX_OVERFLOW: int = int(os.getenv("DATABASE_MAX_OVERFLOW", "20"))

    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379/0")
    REDIS_TTL: int = int(os.getenv("REDIS_TTL", "3600"))

    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    )

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:5173",
    ]

    # OCR
    OCR_ENGINE: str = os.getenv("OCR_ENGINE", "easyocr")
    SUPPORTED_LANGUAGES: str = os.getenv(
        "SUPPORTED_LANGUAGES", "en,hi,ta,te,ml,kn"
    )
    OCR_CONFIDENCE_THRESHOLD: float = float(
        os.getenv("OCR_CONFIDENCE_THRESHOLD", "0.5")
    )

    # File Upload
    MAX_UPLOAD_SIZE: int = int(os.getenv("MAX_UPLOAD_SIZE", "52428800"))  # 50MB
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")

    # Logging
    LOG_DIR: str = os.getenv("LOG_DIR", "./logs")

    class Config:
        env_file = ".env"
        case_sensitive = True


    # Local AI Model Configuration - All models run locally
    AI_MODEL_CACHE_DIR: str = os.getenv("AI_MODEL_CACHE_DIR", "./models")
    USE_GPU: bool = os.getenv("USE_GPU", "false").lower() == "true"
    OCR_MODEL_STORAGE_DIR: str = os.getenv("OCR_MODEL_STORAGE_DIR", "./models/easyocr")
    NLP_SPACY_MODEL: str = os.getenv("NLP_SPACY_MODEL", "en_core_web_sm")
    LANGUAGE_DETECTION_MODEL: str = os.getenv(
        "LANGUAGE_DETECTION_MODEL", "papluca/xlm-roberta-base-language-detection"
    )
    MODEL_AUTO_DOWNLOAD: bool = os.getenv("MODEL_AUTO_DOWNLOAD", "true").lower() == "true"
    MODEL_DOWNLOAD_TIMEOUT: int = int(os.getenv("MODEL_DOWNLOAD_TIMEOUT", "3600"))
    MODEL_DOWNLOAD_RETRIES: int = int(os.getenv("MODEL_DOWNLOAD_RETRIES", "3"))
    HF_HOME: str = os.getenv("HF_HOME", "./models/huggingface_cache")
    MODEL_BATCH_SIZE: int = int(os.getenv("MODEL_BATCH_SIZE", "8"))
    MAX_TEXT_LENGTH: int = int(os.getenv("MAX_TEXT_LENGTH", "512"))
    NUM_WORKERS: int = int(os.getenv("NUM_WORKERS", "2"))
    MEMORY_LIMIT: int = int(os.getenv("MEMORY_LIMIT", "4"))

# Singleton instance
settings = Settings()
