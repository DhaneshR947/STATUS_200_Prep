"""Central application settings.

Everything is environment-driven so the same image runs locally, in Docker, or in
the cloud with zero code changes. `ACTIVE_PACK` and `AI_PROVIDER` are the two knobs
that re-skin / re-power the whole product.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore", case_sensitive=False
    )

    # ----- Core / branding -------------------------------------------------
    app_env: str = "development"
    active_pack: str = "community_safety"
    project_name: str = "STATUS 200"

    # ----- Database --------------------------------------------------------
    database_url: Optional[str] = None
    postgres_user: str = "status200"
    postgres_password: str = "status200pass"
    postgres_host: str = "postgres"
    postgres_port: int = 5432
    postgres_db: str = "status200"

    # ----- Auth / JWT ------------------------------------------------------
    secret_key: str = "change-me-super-secret-hackathon-key"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 10080  # 7 days

    # ----- AI provider -----------------------------------------------------
    ai_provider: str = "groq"  # ollama | gemini | openai | groq
    ollama_base_url: str = "http://host.docker.internal:11434"
    ollama_model: str = "llama3.1"
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-1.5-flash"
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o-mini"
    groq_api_key: Optional[str] = None
    groq_model: str = "llama-3.3-70b-versatile"

    # ----- RAG / vector store ---------------------------------------------
    chroma_host: str = "chromadb"
    chroma_port: int = 8000
    embedding_provider: str = "local"  # local | openai
    embedding_model: str = "text-embedding-3-small"
    rag_chunk_size: int = 1000
    rag_chunk_overlap: int = 150
    rag_top_k: int = 4
    upload_dir: str = "/data/uploads"

    @property
    def sqlalchemy_url(self) -> str:
        """Prefer an explicit DATABASE_URL, otherwise assemble from parts."""
        if self.database_url:
            return self.database_url
        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
