from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]


def _env(name: str, default: str) -> str:
    return os.getenv(name, default)


def _env_int(name: str, default: int) -> int:
    return int(_env(name, str(default)))


def _env_float(name: str, default: float) -> float:
    return float(_env(name, str(default)))


def _env_bool(name: str, default: bool) -> bool:
    return _env(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


@dataclass(slots=True)
class Settings:
    app_name: str = _env("APP_NAME", "Bookxpert RAG Assistant")

    base_dir: Path = BASE_DIR
    raw_data_dir: Path = BASE_DIR / "data" / "raw"
    vector_db_dir: Path = BASE_DIR / "data" / "chroma"
    processed_dir: Path = BASE_DIR / "data" / "processed"

    collection_name: str = _env("CHROMA_COLLECTION", "bookxpert_rag")
    chunk_size: int = _env_int("CHUNK_SIZE", 900)
    chunk_overlap: int = _env_int("CHUNK_OVERLAP", 150)
    top_k: int = _env_int("TOP_K", 5)
    max_chroma_distance: float = _env_float("MAX_CHROMA_DISTANCE", 0.42)

    embedding_provider: str = _env("EMBEDDING_PROVIDER", "openai").lower()
    embedding_model: str = _env("EMBEDDING_MODEL", "text-embedding-3-small")
    generation_provider: str = _env("GENERATION_PROVIDER", "openai").lower()
    generation_model: str = _env("GENERATION_MODEL", "gpt-4o-mini")

    embedding_batch_size: int = _env_int("EMBEDDING_BATCH_SIZE", 64)
    chroma_write_batch_size: int = _env_int("CHROMA_WRITE_BATCH_SIZE", 128)
    request_timeout: int = _env_int("REQUEST_TIMEOUT", 60)

    strict_grounding: bool = _env_bool("STRICT_GROUNDING", True)
    rebuild_index: bool = _env_bool("REBUILD_INDEX", False)
    log_level: str = _env("LOG_LEVEL", "INFO").upper()

    openai_api_key: str = _env("OPENAI_API_KEY", "")
    groq_api_key: str = _env("GROQ_API_KEY", "")
    groq_base_url: str = _env("GROQ_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
    ollama_base_url: str = _env("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")

    def ensure_directories(self) -> None:
        self.raw_data_dir.mkdir(parents=True, exist_ok=True)
        self.vector_db_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}
NO_ANSWER_TEXT = "I don't have enough information in the provided documents to answer this."

settings = Settings()
settings.ensure_directories()
