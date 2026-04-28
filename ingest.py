from __future__ import annotations

import argparse
import json
import logging
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from rag_assistant.chunking import chunk_documents
from rag_assistant.config import SUPPORTED_EXTENSIONS, settings
from rag_assistant.embeddings import EmbeddingClient
from rag_assistant.loaders import load_documents
from rag_assistant.store import VectorStore, write_manifest


def configure_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, settings.log_level, logging.INFO),
        format="%(asctime)s | %(levelname)s | %(message)s",
    )


def run_ingestion(rebuild: bool = False) -> dict:
    raw_files = [
        path
        for path in sorted(settings.raw_data_dir.iterdir())
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    ]
    documents = load_documents(settings.raw_data_dir)
    if not documents:
        raise FileNotFoundError(
            f"No supported files found in {settings.raw_data_dir}. "
            "Add PDF, DOCX, or TXT files before running ingestion."
        )

    chunks = chunk_documents(
        documents=documents,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )

    embedder = EmbeddingClient()
    embeddings = embedder.embed_texts([chunk.text for chunk in chunks])

    store = VectorStore()
    if rebuild:
        store.reset_collection()
    store.upsert_chunks(
        chunks=chunks,
        embeddings=embeddings,
        batch_size=settings.chroma_write_batch_size,
    )

    document_count_by_source = Counter(document.metadata["source"] for document in documents)
    chunk_count_by_source = Counter(chunk.metadata["source"] for chunk in chunks)
    manifest = write_manifest(
        raw_files=raw_files,
        document_count_by_source=document_count_by_source,
        chunk_count_by_source=chunk_count_by_source,
        total_chunks=len(chunks),
    )
    return manifest


def main() -> None:
    configure_logging()

    parser = argparse.ArgumentParser(description="Index source documents into persistent Chroma.")
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="Delete and recreate the collection before indexing.",
    )
    args = parser.parse_args()

    manifest = run_ingestion(rebuild=args.rebuild or settings.rebuild_index)
    logging.info("Ingestion completed successfully.")
    logging.info(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
