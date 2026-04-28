from __future__ import annotations

from pathlib import Path
from typing import Iterable

from rag_assistant.models import Chunk, LoadedDocument

SEPARATORS = ["\n\n", "\n", ". ", "; ", " ", ""]


def _recursive_split(text: str, chunk_size: int) -> list[str]:
    text = text.strip()
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    for separator in SEPARATORS:
        if separator and separator not in text:
            continue

        if not separator:
            return [
                text[index : index + chunk_size].strip()
                for index in range(0, len(text), chunk_size)
                if text[index : index + chunk_size].strip()
            ]

        parts = text.split(separator)
        chunks: list[str] = []
        current = ""

        for part in parts:
            part = part.strip()
            if not part:
                continue

            candidate = part if not current else f"{current}{separator}{part}"
            if len(candidate) <= chunk_size:
                current = candidate
                continue

            if current:
                chunks.append(current.strip())
                current = ""

            if len(part) > chunk_size:
                chunks.extend(_recursive_split(part, chunk_size))
            else:
                current = part

        if current:
            chunks.append(current.strip())

        if chunks:
            return chunks

    return [text]


def _apply_overlap(chunks: list[str], chunk_overlap: int) -> list[str]:
    if not chunks or chunk_overlap <= 0:
        return chunks

    overlapped: list[str] = []
    previous = ""
    for chunk in chunks:
        if not previous:
            overlapped.append(chunk)
            previous = chunk
            continue

        prefix = previous[-chunk_overlap:].strip()
        overlapped.append(f"{prefix} {chunk}".strip() if prefix else chunk)
        previous = chunk
    return overlapped


def _chunk_id(metadata: dict[str, object], chunk_index: int) -> str:
    stem = Path(str(metadata["source"])).stem.replace(" ", "_").lower()
    return (
        f"{stem}:{metadata['location_type']}:"
        f"{metadata['location_value']}:{chunk_index}"
    )


def chunk_documents(
    documents: Iterable[LoadedDocument],
    chunk_size: int,
    chunk_overlap: int,
) -> list[Chunk]:
    chunks: list[Chunk] = []

    for document in documents:
        split_chunks = _recursive_split(document.text, chunk_size)
        overlapped_chunks = _apply_overlap(split_chunks, chunk_overlap)

        for chunk_index, chunk_text in enumerate(overlapped_chunks):
            metadata = dict(document.metadata)
            metadata["chunk_index"] = chunk_index
            metadata["chunk_id"] = _chunk_id(metadata, chunk_index)
            metadata["char_count"] = len(chunk_text)
            chunks.append(Chunk(text=chunk_text, metadata=metadata))

    return chunks

