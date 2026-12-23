from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    APP_NAME: str = "高校AI学术事务轻量化助手"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    DATABASE_URL: str = "sqlite+aiosqlite:///./data/academic.db"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_ENABLED: bool = False
    REDIS_RULE_TTL: int = 3600

    JWT_SECRET_KEY: str = "local-simulated-secret-key-for-dev-only"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = 24

    FILE_STORAGE_ROOT: str = "./data/uploads"
    FILE_MAX_SIZE_MB: int = 10
    FILE_ALLOWED_FORMATS: list[str] = ["jpg", "jpeg", "png", "pdf"]

    OCR_TIMEOUT_SECONDS: int = 10
    PRECHECK_MAX_BATCH: int = 50
    PRECHECK_TIMEOUT_SECONDS: int = 30

    EXPORT_MAX_STUDENTS: int = 10000
    RANKING_TIMEOUT_SECONDS: int = 5

    LOG_LEVEL: str = "INFO"

    DUPLICATE_UPLOAD_WINDOW_SECONDS: int = 60

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()