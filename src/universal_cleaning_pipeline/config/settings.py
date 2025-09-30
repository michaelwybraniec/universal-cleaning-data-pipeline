"""Application settings and configuration management."""

import os
from functools import lru_cache
from typing import Optional, List, Dict, Any

from pydantic import Field, validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Application
    app_name: str = "Universal Data Cleaning Pipeline"
    app_version: str = "0.1.0"
    debug: bool = Field(default=False, env="DEBUG")
    environment: str = Field(default="development", env="ENVIRONMENT")
    
    # API Configuration
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")
    api_prefix: str = Field(default="/api/v1", env="API_PREFIX")
    cors_origins: List[str] = Field(default=["*"], env="CORS_ORIGINS")
    
    # Security
    secret_key: str = Field(default="dev-secret-key-change-in-production", env="SECRET_KEY")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(default=7, env="REFRESH_TOKEN_EXPIRE_DAYS")
    
    # Database - PostgreSQL
    postgres_host: str = Field(default="localhost", env="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, env="POSTGRES_PORT")
    postgres_user: str = Field(default="user", env="POSTGRES_USER")
    postgres_password: str = Field(default="password", env="POSTGRES_PASSWORD")
    postgres_db: str = Field(default="pipeline_db", env="POSTGRES_DB")
    
    # Database - MongoDB
    mongodb_url: str = Field(default="mongodb://localhost:27017", env="MONGODB_URL")
    mongodb_db: str = Field(default="pipeline_db", env="MONGODB_DB")
    
    # Database - Redis
    redis_url: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    redis_db: int = Field(default=0, env="REDIS_DB")
    
    # Kafka Configuration
    kafka_bootstrap_servers: List[str] = Field(
        default=["localhost:9092"], env="KAFKA_BOOTSTRAP_SERVERS"
    )
    kafka_topic_prefix: str = Field(default="ucdp", env="KAFKA_TOPIC_PREFIX")
    
    # Processing Configuration
    max_workers: int = Field(default=4, env="MAX_WORKERS")
    chunk_size: int = Field(default=10000, env="CHUNK_SIZE")
    max_file_size_mb: int = Field(default=100, env="MAX_FILE_SIZE_MB")
    
    # Storage Configuration
    data_storage_path: str = Field(default="./data", env="DATA_STORAGE_PATH")
    temp_storage_path: str = Field(default="./tmp", env="TEMP_STORAGE_PATH")
    
    # Quality Thresholds
    quality_thresholds: Dict[str, float] = Field(
        default={
            "completeness": 0.9,
            "accuracy": 0.85,
            "consistency": 0.8,
            "validity": 0.9,
            "uniqueness": 0.95,
            "timeliness": 0.8,
        },
        env="QUALITY_THRESHOLDS"
    )
    
    # Monitoring
    enable_metrics: bool = Field(default=True, env="ENABLE_METRICS")
    metrics_port: int = Field(default=9090, env="METRICS_PORT")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Rate Limiting
    rate_limit_requests: int = Field(default=1000, env="RATE_LIMIT_REQUESTS")
    rate_limit_window: int = Field(default=3600, env="RATE_LIMIT_WINDOW")  # seconds
    
    @validator("cors_origins", pre=True, always=True)
    def parse_cors_origins(cls, v: Any) -> List[str]:
        """Parse CORS origins from string or list."""
        if v is None:
            return ["*"]
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        if isinstance(v, list):
            return v
        return ["*"]
    
    @validator("kafka_bootstrap_servers", pre=True)
    def parse_kafka_servers(cls, v: Any) -> List[str]:
        """Parse Kafka bootstrap servers from string or list."""
        if isinstance(v, str):
            return [server.strip() for server in v.split(",")]
        return v
    
    @validator("secret_key")
    def validate_secret_key(cls, v: str) -> str:
        """Validate secret key is provided."""
        if not v or v == "dev-secret-key-change-in-production":
            import os
            if os.getenv("ENVIRONMENT", "development") == "production":
                raise ValueError("SECRET_KEY must be changed in production")
        return v
    
    @property
    def postgres_url(self) -> str:
        """Get PostgreSQL connection URL."""
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )
    
    @property
    def async_postgres_url(self) -> str:
        """Get async PostgreSQL connection URL."""
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )
    
    class Config:
        """Pydantic config."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        # Don't try to parse env vars as JSON for list fields
        env_parse_none_str = None


@lru_cache()
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()
