"""
Application settings and configuration
"""
import os
from typing import List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings"""
    
    # Database Configuration
    database_url: str = os.getenv("DATABASE_URL", "postgresql://aureliahr_user:aureliahr_password@localhost:5432/aureliahr_db")
    database_url_test: str = os.getenv("DATABASE_URL_TEST", "postgresql://aureliahr_user:aureliahr_password@localhost:5432/aureliahr_test_db")
    
    # Redis Configuration
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    celery_broker_url: str = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    celery_result_backend: str = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
    
    # JWT Configuration
    secret_key: str = os.getenv("SECRET_KEY", "your-super-secret-key-change-in-production")
    algorithm: str = os.getenv("ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    refresh_token_expire_days: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    
    # AI/LLM Configuration
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ai_model: str = os.getenv("AI_MODEL", "llama3.2")
    ai_max_tokens: int = int(os.getenv("AI_MAX_TOKENS", "1000"))
    ai_temperature: float = float(os.getenv("AI_TEMPERATURE", "0.7"))
    
    # Email Configuration
    mail_username: str = os.getenv("MAIL_USERNAME", "your-email@gmail.com")
    mail_password: str = os.getenv("MAIL_PASSWORD", "your-app-password")
    mail_from: str = os.getenv("MAIL_FROM", "your-email@gmail.com")
    mail_port: int = int(os.getenv("MAIL_PORT", "587"))
    mail_server: str = os.getenv("MAIL_SERVER", "smtp.gmail.com")
    mail_tls: bool = os.getenv("MAIL_TLS", "True").lower() == "true"
    mail_ssl: bool = os.getenv("MAIL_SSL", "False").lower() == "true"
    
    # Application Configuration
    app_name: str = os.getenv("APP_NAME", "AureliaHR Backend")
    app_version: str = os.getenv("APP_VERSION", "1.0.0")
    debug: bool = os.getenv("DEBUG", "True").lower() == "true"
    environment: str = os.getenv("ENVIRONMENT", "development")
    
    # Security Configuration
    encryption_key: str = os.getenv("ENCRYPTION_KEY", "your-32-character-encryption-key-here")
    bcrypt_rounds: int = int(os.getenv("BCRYPT_ROUNDS", "12"))
    
    # CORS Configuration
    allowed_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:8080", 
        "http://localhost:8000"
    ]
    allowed_methods: List[str] = ["GET", "POST", "PUT", "DELETE", "PATCH"]
    allowed_headers: List[str] = ["*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Create settings instance
settings = Settings()
