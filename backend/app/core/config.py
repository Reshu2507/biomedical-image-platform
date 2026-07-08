import os
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl, validator

class Settings(BaseSettings):
    PROJECT_NAME: str = "BioMed Vision Suite"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92" # Placeholder for JWT signatures
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8 # 8 days
    
    # Database Configurations
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "biomed_db"
    POSTGRES_PORT: str = "5432"
    DATABASE_URL: str = ""

    # Cache Configurations
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_URL: str = ""

    # Path Configurations
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    STORAGE_DIR: Path = BASE_DIR / "data"
    UPLOAD_DIR: Path = STORAGE_DIR / "uploads"
    PREPROCESSED_DIR: Path = STORAGE_DIR / "preprocessed"
    SEGMENTED_DIR: Path = STORAGE_DIR / "segmented"
    HEATMAP_DIR: Path = STORAGE_DIR / "heatmaps"
    REPORT_DIR: Path = STORAGE_DIR / "reports"
    MODEL_WEIGHTS_DIR: Path = STORAGE_DIR / "weights"

    # CORS Configurations
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]

    @validator("DATABASE_URL", pre=True)
    def assemble_db_connection(cls, v: str, values: dict) -> str:
        if v:
            return v
        return f"postgresql://{values.get('POSTGRES_USER')}:{values.get('POSTGRES_PASSWORD')}@{values.get('POSTGRES_SERVER')}:{values.get('POSTGRES_PORT')}/{values.get('POSTGRES_DB')}"

    @validator("REDIS_URL", pre=True)
    def assemble_redis_connection(cls, v: str, values: dict) -> str:
        if v:
            return v
        return f"redis://{values.get('REDIS_HOST')}:{values.get('REDIS_PORT')}/0"

    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()

# Ensure directories exist
for directory in [
    settings.STORAGE_DIR,
    settings.UPLOAD_DIR,
    settings.PREPROCESSED_DIR,
    settings.SEGMENTED_DIR,
    settings.HEATMAP_DIR,
    settings.REPORT_DIR,
    settings.MODEL_WEIGHTS_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)
