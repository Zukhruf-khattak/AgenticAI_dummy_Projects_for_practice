"""
app/core/config.py — Centralized Application Configuration
===========================================================
All configuration values come from environment variables.
This file uses Pydantic's BaseSettings to:
    1. Load values from .env automatically
    2. Validate types at startup (not at runtime)
    3. Provide a single source of truth for all config

Why Pydantic BaseSettings?
    - Type validation at startup catches misconfiguration early
    - Environment variables are automatically cast to the right type
    - Provides a clean API: settings.DATABASE_URL instead of os.getenv(...)
    - Supports secrets files for Docker deployments

IMPORTANT: Never import config from inside functions; import `settings` at
the module level so validation happens at startup, not on first request.
"""

from functools import lru_cache
from typing import Any

from pydantic import field_validator, AnyHttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Pydantic will:
    - Read from .env file (if it exists)
    - Override with actual environment variables
    - Validate types and raise errors at startup if required values are missing
    """

    model_config = SettingsConfigDict(
        env_file=".env",           # Load from .env in the working directory
        env_file_encoding="utf-8",
        case_sensitive=True,       # DATABASE_URL ≠ database_url
        extra="ignore",            # Ignore unknown env vars (safer for Docker)
    )

    # ─── Application ─────────────────────────────────────────────────────────
    APP_NAME: str = "Multi-Agent Research Assistant"
    APP_VERSION: str = "0.1.0"
    # ENVIRONMENT controls: doc visibility, debug mode, log verbosity
    ENVIRONMENT: str = "development"  # development | staging | production
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # ─── CORS ────────────────────────────────────────────────────────────────
    # List of allowed frontend origins. In development: http://localhost:5173
    # In production: your deployed frontend domain.
    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: Any) -> list[str]:
        """Allow origins to be specified as a comma-separated string or JSON list."""
        if isinstance(v, str) and not v.startswith("["):
            return [origin.strip() for origin in v.split(",")]
        return v

    # ─── Database ────────────────────────────────────────────────────────────
    # asyncpg is required for async database operations with SQLAlchemy.
    # Format: postgresql+asyncpg://user:password@host:port/dbname
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/research_assistant"

    # Connection pool settings for production performance
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30

    # ─── LLM Configuration ───────────────────────────────────────────────────
    # We abstract the LLM provider so that any OpenAI-compatible API works:
    #   - OpenAI (api.openai.com)
    #   - Azure OpenAI
    #   - Groq (api.groq.com/openai)
    #   - Local Ollama (http://localhost:11434/v1)
    #   - Google Gemini (via OpenAI-compatible wrapper)
    LLM_API_KEY: str = "your-api-key-here"
    LLM_MODEL: str = "gpt-4o-mini"
    LLM_BASE_URL: str = "https://api.openai.com/v1"
    LLM_TEMPERATURE: float = 0.1      # Low temperature = more deterministic outputs
    LLM_MAX_TOKENS: int = 4096
    LLM_TIMEOUT: int = 120            # Seconds before LLM call times out

    # ─── Embeddings ──────────────────────────────────────────────────────────
    # Used for RAG: converting text chunks to vectors for similarity search
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_DIMENSION: int = 1536   # Must match the model's output dimension

    # ─── Search API ──────────────────────────────────────────────────────────
    # The research agents use a search API to find web sources.
    # Supported providers: tavily | serper | brave
    # Tavily is recommended — it's designed for AI agent use cases.
    SEARCH_API_KEY: str = "your-search-api-key-here"
    SEARCH_PROVIDER: str = "tavily"   # tavily | serper | brave
    SEARCH_MAX_RESULTS: int = 10      # Per search query
    SEARCH_TIMEOUT: int = 30          # Seconds

    # ─── Authentication ───────────────────────────────────────────────────────
    # JWT_SECRET_KEY must be a cryptographically random string.
    # Generate with: openssl rand -hex 32
    JWT_SECRET_KEY: str = "change-this-to-a-real-secret-key-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours

    # ─── Research Workflow ───────────────────────────────────────────────────
    # Safety limit: prevents infinite agent loops when evidence is always
    # "insufficient". The workflow will force-complete after this many iterations.
    MAX_RESEARCH_ITERATIONS: int = 3

    # Minimum number of sources required before quality threshold is considered met
    MIN_SOURCES_THRESHOLD: int = 3

    # ─── File Uploads ────────────────────────────────────────────────────────
    MAX_UPLOAD_SIZE_MB: int = 50
    ALLOWED_UPLOAD_TYPES: list[str] = ["pdf", "txt", "docx", "md"]
    UPLOAD_DIRECTORY: str = "./uploads"

    # ─── MCP ─────────────────────────────────────────────────────────────────
    # MCP server configuration (Phase 8)
    MCP_SERVER_URL: str = "http://localhost:8001"
    MCP_ENABLED: bool = False  # Disabled until Phase 8

    # ─── Redis (optional, for task queue) ───────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379"

    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"


# ---------------------------------------------------------------------------
# Singleton Pattern via lru_cache
# ---------------------------------------------------------------------------
# @lru_cache ensures Settings() is only instantiated once, even if
# get_settings() is called from multiple modules.
# This prevents repeated .env file reads and validates config only once.
@lru_cache()
def get_settings() -> Settings:
    """Return the cached application settings instance."""
    return Settings()


# Module-level singleton — import `settings` directly in other modules
settings = get_settings()
