"""Central configuration for the SciLens backend.

All settings are environment-driven (see ``.env.example``) and loaded once per
process through :func:`get_settings`.
"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- App ---
    APP_NAME: str = "SciLens Research Intelligence Platform"
    VERSION: str = "1.0.0"
    ENV: str = "development"
    DEBUG: bool = True

    # --- Security ---
    # In production set a long random value:
    #   python -c "import secrets; print(secrets.token_hex(32))"
    SECRET_KEY: str = "dev-secret-change-me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7
    # Empty => auto-generated Fernet key persisted to ./data/encryption.key
    ENCRYPTION_KEY: str = ""

    # --- Database ---
    DATABASE_URL: str = "sqlite:///./scilens.db"
    REDIS_URL: str = ""

    # --- CORS ---
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:4173"

    # --- Storage ---
    DATA_DIR: str = "./data"
    MAX_UPLOAD_MB: int = 50

    # --- Roles ---
    DEFAULT_ROLE: str = "researcher"

    # --- Embeddings ---
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIM: int = 384
    HASH_EMBEDDING_DIM: int = 2048
    # numpy | faiss | chromadb
    VECTOR_BACKEND: str = "numpy"

    # --- LLM ---
    # auto | openai | anthropic | gemini | groq | deepseek | openrouter | ollama
    LLM_PROVIDER: str = "auto"

    # --- Bootstrap ---
    DEFAULT_ADMIN_EMAIL: str = "admin@scilens.ai"
    DEFAULT_ADMIN_PASSWORD: str = "admin123"
    SEED_ON_STARTUP: bool = False

    # --- Performance ---
    CACHE_TTL_SECONDS: int = 300
    RATE_LIMIT_ENABLED: bool = True

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def data_dir(self) -> Path:
        d = Path(self.DATA_DIR)
        d.mkdir(parents=True, exist_ok=True)
        return d

    @property
    def vectors_dir(self) -> Path:
        d = self.data_dir / "vectors"
        d.mkdir(parents=True, exist_ok=True)
        return d

    @property
    def uploads_dir(self) -> Path:
        d = self.data_dir / "uploads"
        d.mkdir(parents=True, exist_ok=True)
        return d


@lru_cache
def get_settings() -> Settings:
    return Settings()
