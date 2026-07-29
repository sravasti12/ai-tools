import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

class Settings:
    qdrant_url: str = os.getenv("QDRANT_URL", "http://localhost:6333")
    qdrant_api_key: str | None = os.getenv("QDRANT_API_KEY")
    postgres_dsn: str = os.getenv("POSTGRES_DSN", "postgresql+asyncpg://user:password@localhost:5432/rag")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    llm_provider: str = os.getenv("LLM_PROVIDER", "generic")
    llm_api_url: str = os.getenv("LLM_API_URL", "http://localhost:8000")
    llm_api_key: str | None = os.getenv("LLM_API_KEY")
    llm_api_key_type: str = os.getenv("LLM_API_KEY_TYPE", "bearer")
    embeddings_api_url: str = os.getenv("EMBEDDINGS_API_URL", "http://localhost:8000")
    embeddings_api_key: str | None = os.getenv("EMBEDDINGS_API_KEY")
    embeddings_api_key_type: str = os.getenv("EMBEDDINGS_API_KEY_TYPE", "bearer")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    embeddings_model: str = os.getenv("EMBEDDINGS_MODEL", "text-embedding-3-small")
    allow_text2sql: bool = os.getenv("ALLOW_TEXT2SQL", "true").lower() == "true"
    approval_timeout_seconds: int = int(os.getenv("APPROVAL_TIMEOUT_SECONDS", "20"))

settings = Settings()
