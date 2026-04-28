from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class LoadedDocument:
    text: str
    metadata: dict[str, Any]


@dataclass(slots=True)
class Chunk:
    text: str
    metadata: dict[str, Any]


@dataclass(slots=True)
class RetrievedChunk:
    text: str
    metadata: dict[str, Any]
    distance: float
    citation: str


@dataclass(slots=True)
class AnswerResult:
    answer: str
    sources: list[str]
    retrieved_chunks: list[RetrievedChunk]

