from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    database_url: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/todo_db")
    jwt_secret: str = os.getenv("JWT_SECRET")  # Required - no default provided for security
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    jwt_expiration_hours: int = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))
    cors_origins: str = os.getenv("CORS_ORIGINS", "http://localhost:3000")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"
    log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()
    rate_limit_chat: str = os.getenv("RATE_LIMIT_CHAT", "30/minute")

    model_config = {"env_file": ".env", "extra": "ignore"}

settings = Settings()