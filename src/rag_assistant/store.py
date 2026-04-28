from __future__ import annotations

import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import chromadb

from rag_assistant.config import settings
from rag_assistant.models import Chunk


def sha256_for_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file_handle:
        for block in iter(lambda: file_handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


class VectorStore:
    def __init__(self, collection_name: str | None = None) -> None:
        self.client = chromadb.PersistentClient(path=str(settings.vector_db_dir))
        self.collection_name = collection_name or settings.collection_name

    def reset_collection(self) -> None:
        try:
            self.client.delete_collection(self.collection_name)
        except Exception:
            pass

    def get_or_create_collection(self):
        return self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def get_collection(self):
        try:
            return self.client.get_collection(name=self.collection_name)
        except Exception as exc:
            raise RuntimeError(
                "Could not open the vector collection. Run `python3 ingest.py --rebuild` first."
            ) from exc

    def upsert_chunks(
        self,
        chunks: list[Chunk],
        embeddings: list[list[float]],
        batch_size: int,
    ) -> int:
        collection = self.get_or_create_collection()

        ids = [chunk.metadata["chunk_id"] for chunk in chunks]
        metadatas = [chunk.metadata for chunk in chunks]
        documents = [chunk.text for chunk in chunks]

        for start in range(0, len(chunks), batch_size):
            end = start + batch_size
            collection.upsert(
                ids=ids[start:end],
                metadatas=metadatas[start:end],
                documents=documents[start:end],
                embeddings=embeddings[start:end],
            )

        return collection.count()


def write_manifest(
    *,
    raw_files: list[Path],
    document_count_by_source: Counter[str],
    chunk_count_by_source: Counter[str],
    total_chunks: int,
) -> dict[str, Any]:
    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "collection_name": settings.collection_name,
        "embedding_provider": settings.embedding_provider,
        "embedding_model": settings.embedding_model,
        "generation_provider": settings.generation_provider,
        "generation_model": settings.generation_model,
        "chunk_size": settings.chunk_size,
        "chunk_overlap": settings.chunk_overlap,
        "top_k": settings.top_k,
        "max_chroma_distance": settings.max_chroma_distance,
        "strict_grounding": settings.strict_grounding,
        "embedding_batch_size": settings.embedding_batch_size,
        "chroma_write_batch_size": settings.chroma_write_batch_size,
        "documents_loaded": sum(document_count_by_source.values()),
        "chunks_indexed": total_chunks,
        "files": [
            {
                "source": file_path.name,
                "sha256": sha256_for_file(file_path),
                "byte_size": file_path.stat().st_size,
                "page_or_section_units_loaded": document_count_by_source[file_path.name],
                "chunks_indexed": chunk_count_by_source[file_path.name],
            }
            for file_path in sorted(raw_files)
        ],
    }

    manifest_path = settings.processed_dir / "index_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
