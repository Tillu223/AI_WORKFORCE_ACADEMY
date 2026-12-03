"""Core application configuration."""

from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application Metadata
    APP_NAME: str = "AI Workforce Academy Backend"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    # Server Configuration
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    RELOAD: bool = False

    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Database Configuration (Supabase PostgreSQL or local)
    # Note: postgresql:// URLs are auto-converted to postgresql+asyncpg:// at runtime
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/ai_workforce_academy"
    DATABASE_ECHO: bool = False
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    DATABASE_POOL_RECYCLE: int = 3600

    # AWS Configuration
    AWS_REGION: str = "ap-southeast-2"
    AWS_S3_BUCKET: str = "ai-workforce-academy-dev"
    AWS_S3_PREFIX: str = "uploads/"
    AWS_S3_MAX_UPLOAD_SIZE: int = 52428800  # 50MB

    # Bedrock Configuration
    BEDROCK_MODEL_ID: str = "anthropic.claude-3-sonnet-20240229-v1:0"
    BEDROCK_EMBEDDING_MODEL_ID: str = "amazon.titan-embed-text-v2:0"
    BEDROCK_MAX_TOKENS: int = 2048
    BEDROCK_TEMPERATURE: float = 0.7
    BEDROCK_TOP_P: float = 0.9

    # RAG Configuration
    CHUNK_SIZE: int = 1024
    CHUNK_OVERLAP: int = 256
    PGVECTOR_DIMENSION: int = 1024  # Titan Embed v2 produces 1024-dim vectors
    SIMILARITY_THRESHOLD: float = 0.7
    RAG_ENABLED: bool = True

    # Document Ingestion
    MAX_FILE_SIZE: int = 52428800  # 50MB
    ALLOWED_FILE_TYPES: str = "pdf,doc,docx,txt,pptx,png,jpg"
    TEMP_UPLOAD_DIR: str = "/tmp/uploads"

    # LangChain Configuration
    LANGCHAIN_API_KEY: Optional[str] = None
    LANGCHAIN_TRACING_V2: bool = False

    # Authentication & Authorization
    AUTH_PROVIDER: str = "microsoft-entra-id"
    ENABLE_RBAC: bool = True
    DEFAULT_ROLE: str = "trainee"

    # CORS Configuration
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    CORS_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: str = "*"
    CORS_ALLOW_HEADERS: str = "*"

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60

    # Redis (for caching)
    REDIS_URL: Optional[str] = "redis://localhost:6379/0"
    REDIS_CACHE_TTL: int = 3600

    # Email Configuration
    SMTP_SERVER: Optional[str] = None
    SMTP_PORT: Optional[int] = None
    SENDER_EMAIL: Optional[str] = None

    # Monitoring
    MONITORING_ENABLED: bool = True
    CLOUDWATCH_LOG_GROUP: str = "/aws/aiworkforceacademy/app"
    CLOUDWATCH_LOG_STREAM: str = "backend"

    # Feature Flags
    ENABLE_CHAT: bool = True
    ENABLE_ASSESSMENTS: bool = True
    ENABLE_MICROSOFT_TEAMS: bool = False
    ENABLE_ANALYTICS: bool = False

    class Config:
        """Pydantic config."""

        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
