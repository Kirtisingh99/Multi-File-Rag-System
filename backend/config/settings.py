"""Application configuration.

All settings are loaded from environment variables (or a local ``.env`` file)
and validated through Pydantic. This keeps configuration in one place and makes
the app easy to reconfigure without touching business logic.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root = backend/ directory (two levels up from this file).
BACKEND_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Strongly-typed application settings.

    Values can be overridden via environment variables. See ``.env.example``
    for the full list of supported keys.
    """

    model_config = SettingsConfigDict(
        # Resolve the .env relative to the backend package so the app works
        # regardless of the current working directory.
        env_file=(str(BACKEND_ROOT / ".env"), ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- General ---------------------------------------------------------
    app_name: str = "Multi-File RAG Query System"
    environment: str = Field(default="development")
    log_level: str = Field(default="INFO")

    # --- Server ----------------------------------------------------------
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)

    # CORS: comma-separated list of allowed origins.
    cors_origins: str = Field(default="http://localhost:5173,http://localhost:3000")

    # --- Storage paths ---------------------------------------------------
    data_dir: Path = Field(default=BACKEND_ROOT / "data")
    upload_dir: Path = Field(default=BACKEND_ROOT / "data" / "uploads")
    index_dir: Path = Field(default=BACKEND_ROOT / "data" / "index")

    # --- Embeddings ------------------------------------------------------
    embedding_model: str = Field(default="sentence-transformers/all-MiniLM-L6-v2")
    embedding_device: str = Field(default="cpu")

    # --- Chunking defaults ----------------------------------------------
    chunk_size: int = Field(default=1000)
    chunk_overlap: int = Field(default=150)
    top_k: int = Field(default=4)

    # --- LLM provider ----------------------------------------------------
    # Supported: "ollama", "openai_compatible"
    llm_provider: str = Field(default="ollama")
    llm_model: str = Field(default="llama3.2")
    llm_temperature: float = Field(default=0.1)
    llm_max_tokens: int = Field(default=1024)

    # Ollama
    ollama_base_url: str = Field(default="http://localhost:11434")

    # OpenAI-compatible endpoint (LM Studio, vLLM, etc.)
    openai_base_url: str = Field(default="http://localhost:1234/v1")
    openai_api_key: str = Field(default="not-needed")

    @property
    def cors_origin_list(self) -> list[str]:
        """Return CORS origins as a clean list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    def ensure_directories(self) -> None:
        """Create the storage directories if they do not exist."""
        for directory in (self.data_dir, self.upload_dir, self.index_dir):
            directory.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    """Return a cached ``Settings`` instance (singleton)."""
    settings = Settings()
    settings.ensure_directories()
    return settings
