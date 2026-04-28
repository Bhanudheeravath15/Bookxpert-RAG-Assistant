# Production-Ready RAG Plan for the Bookxpert Internship Assignment

## Recommended Foundation

### Document Selection Strategy

The strongest document set for this assignment is not a random mix of PDFs. It should feel like a mini enterprise knowledge base with a coherent theme, so that your demo feels like a real product rather than a classroom toy. I recommend a theme of **AI adoption, governance, and sector-specific risk** across business, education, finance, and science. That gives you a credible “executive research assistant” angle, creates natural cross-document questions, and keeps every document long enough to exercise chunking, retrieval, and citations. All five documents below are public, downloadable, and comfortably exceed the assignment’s minimum size; the PDFs I verified are 48, 48, 24, 300, and 60 pages respectively. citeturn13view0turn16view0turn13view2turn13view3turn13view4

I recommend these five files:

- **Artificial Intelligence Risk Management Framework 1.0** from the entity["organization","National Institute of Standards and Technology","us standards agency"]. Use it as your governance and trustworthiness anchor. It explicitly defines trustworthy AI characteristics and the GOVERN / MAP / MEASURE / MANAGE framework, which makes it perfect for grounded policy-style questions. citeturn13view0turn17view1turn17view3
- **Guidance for Generative AI in Education and Research** from entity["organization","UNESCO","un education agency"]. This gives you education-sector risks, AI literacy, policy planning, and practical guidance for learners and institutions. citeturn16view0turn19view1turn19view2turn19view3
- **Generative Artificial Intelligence in Finance: Risk Considerations** from the entity["organization","International Monetary Fund","global financial institution"]. This adds finance-specific issues such as embedded bias, privacy, hallucinations, concentration risk, and human supervision. citeturn13view2turn18view0turn18view3turn18view4
- **Artificial Intelligence in Science** from the entity["organization","OECD","economic cooperation body"]. This broad report gives you science-system and research-governance perspectives, plus knowledge bases, transparency, reproducibility, and public-investment themes. citeturn13view3turn20view1turn20view2turn20view3
- **AI Index Report 2026 Chapter 4 Economy** from entity["organization","Stanford Human-Centered AI","stanford institute"]. This adds current business and adoption signals, including AI investment and adoption trends, so your RAG assistant can answer strategy questions instead of only policy questions. citeturn13view4turn21view0turn21view2

Use the following exact download commands and save them into `data/raw/` with recruiter-friendly filenames:

```bash
mkdir -p data/raw

curl -L "https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf" \
  -o data/raw/nist_ai_rmf_1_0.pdf

curl -L "https://sea-vet.net/images/seb/e-library/doc_file/1417/386693eng.pdf" \
  -o data/raw/unesco_genai_education_research.pdf

curl -L "https://www.imf.org/-/media/files/publications/ftn063/2023/english/ftnea2023006.pdf" \
  -o data/raw/imf_genai_finance_risks.pdf

curl -L "https://www.oecd.org/content/dam/oecd/en/publications/reports/2023/06/artificial-intelligence-in-science_4f3d6efd/a8d820bd-en.pdf" \
  -o data/raw/oecd_ai_in_science.pdf

curl -L "https://hai.stanford.edu/assets/files/ai_index_report_2026_chapter_4_economy.pdf" \
  -o data/raw/ai_index_2026_economy.pdf
```

This set is especially good because it supports both **single-document** and **cross-document** queries: governance versus sector risk, AI literacy versus financial supervision, knowledge infrastructure versus economic adoption, and public investment versus trustworthiness. Those are exactly the kinds of comparison questions that make a RAG demo feel “real.” citeturn17view1turn18view4turn19view2turn20view1turn21view0

### Full Tech Stack Recommendation

My recommended build for a three-day internship submission is:

**PyMuPDF + python-docx + custom recursive chunker + OpenAI `text-embedding-3-small` + Chroma PersistentClient + GPT-4o mini + raw Python orchestration + Streamlit + CLI.**

That stack is strong because it stays small, understandable, and interview-friendly while still using tools built for real retrieval systems. citeturn32view0turn32view1turn30view0turn32view5turn32view6turn25view1turn32view2

For document loading, use **PyMuPDF** for PDFs and **python-docx** for DOCX, with plain Python for TXT. PyMuPDF exposes page-level text extraction via `Page.get_text(...)`, and its own docs explicitly call out LLM and RAG-oriented extraction paths. `python-docx` cleanly loads a `.docx` file into a `Document` object and exposes paragraphs and sections in order. That lets you retain page numbers for PDFs and section numbers for DOCX/TXT without introducing heavy framework abstractions. citeturn32view0turn7search8turn32view1

For chunking, the best beginner-friendly strategy is **recursive paragraph-aware character chunking** with overlap. LangChain’s docs recommend recursive splitting for generic text because it tries to keep paragraphs, then sentences, then words together, and they explicitly recommend that approach as the default place to start for most use cases. I would mirror that logic in your own custom chunker instead of importing LangChain, because the logic is easy to explain in an interview and makes your implementation feel more original. My exact recommendation is **`chunk_size=900` characters** and **`chunk_overlap=150` characters**. That is small enough to preserve citation precision and large enough to keep meaningful local context, especially when you are chunking page-by-page PDFs. citeturn34view0turn34view1

For embeddings, the best hosted option here is **OpenAI `text-embedding-3-small`**. OpenAI documents it as a third-generation embedding model, with a default vector size of 1536 and a price of **$0.02 per 1M tokens**, which is extremely affordable for five PDFs and repeated testing. It is the easiest “good enough” choice for a short project because you get strong quality, easy batching, and minimal local setup. citeturn25view0turn30view0

If you need a zero-API-cost fallback, use **`sentence-transformers/all-MiniLM-L6-v2`** offline. The Sentence Transformers docs say `all-mpnet-base-v2` gives the best quality, while `all-MiniLM-L6-v2` is about **5x faster** and still offers good quality. For a beginner internship project, that makes `all-MiniLM-L6-v2` the right offline fallback, because it reduces CPU pain while still being respectable. citeturn5search1

If you want purely local embeddings through entity["organization","Ollama","local llm platform"], the current Ollama docs expose `/api/embed` and accept either a single string or an array of strings, so batching is possible there too. Their docs currently recommend models such as `embeddinggemma`, `qwen3-embedding`, and `all-minilm` for embeddings. That is a good privacy-preserving option, but it is not the fastest path to a polished result in three days unless you already run Ollama comfortably. citeturn24search0turn25view3turn24search2

For the vector database, **ChromaDB** is the best fit for this assignment. Chroma’s docs position it as retrieval infrastructure that stores embeddings **with metadata**, supports search and metadata filtering, and offers a **PersistentClient** that writes to disk locally. That matches your assignment exactly: persistent storage, filename/page metadata, and a tiny amount of setup. For this project I recommend local `PersistentClient` during development. Chroma’s own docs note that `PersistentClient` is intended for local development and testing, and that server-backed Chroma is the better production deployment pattern. citeturn32view5turn32view6

Compared with Chroma, **FAISS** is excellent at efficient similarity search and even supports batch search, but its docs describe it as a library for similarity search and clustering rather than a full turnkey document-and-metadata store. It is a great lower-level choice if you want to manage persistence, IDs, and payloads yourself. That is useful interview knowledge, but it adds plumbing you do not need for this assignment. **Qdrant** is the most production-ready of the three as a true vector engine, supports payloads and local Docker deployment, and even recommends payload indexes for filtered search, but it adds more operational setup than Chroma. So the right answer is: **Chroma now, Qdrant later, FAISS only if you want to hand-build everything.** citeturn33view1turn33view0turn32view5turn32view6

For generation, the best hosted model for this project is **GPT-4o mini**. Its model page lists **$0.15 input / $0.60 output per 1M text tokens**, and it supports the chat and responses-style endpoints you need for grounded answer synthesis. That gives you better consistency than most local models while keeping cost very low for a small corpus. citeturn25view1

If you prefer the Google stack, the current Google docs foreground **Gemini 2.5 Flash** rather than the older 1.5 family. Google describes it as a price-performance model for low-latency, high-volume tasks, and the current pricing page shows **$0.30 input / $2.50 output per 1M tokens** for standard usage, with a free tier. That makes it viable, but still more expensive than GPT-4o mini for this exact RAG pattern. citeturn26view0turn28view0

If you want a fully local generator, Ollama runs its API on `http://localhost:11434/api` by default. That is excellent for privacy and zero usage cost, but quality, latency, and RAM needs depend heavily on your chosen local model and machine. For a judged internship assignment, I would not make local generation the default unless API access is impossible. citeturn24search2

For framework choice, **raw implementation** is the best interview answer, with a conscious nod to **LangChain** and **LlamaIndex**. LangChain’s docs emphasize its broad integrations and prebuilt agent architecture. LlamaIndex’s docs emphasize document parsing, extraction, indexing, and retrieval. Both are useful, but a short RAG assignment stands out more when you can walk line-by-line through your own loader, chunker, embedder, prompt builder, and citation mapper. That makes your design easier to defend under questioning. citeturn32view3turn32view4turn38view1

## System Design

### Complete Project Architecture

The architecture should separate **indexing** from **querying** completely. You run `ingest.py` only when documents change. You run `query.py`, `cli.py`, or `app.py` when asking questions. That directly satisfies the assignment requirement that the system must not re-index on every run. Chroma’s persistent client then gives you an on-disk vector store that reloads across sessions. citeturn32view6turn22search1

The project tree I recommend is:

```text
bookxpert-rag/
├── app.py
├── cli.py
├── config.py
├── ingest.py
├── query.py
├── requirements.txt
├── .env.example
├── README.md
├── data/
│   ├── raw/
│   │   ├── nist_ai_rmf_1_0.pdf
│   │   ├── unesco_genai_education_research.pdf
│   │   ├── imf_genai_finance_risks.pdf
│   │   ├── oecd_ai_in_science.pdf
│   │   └── ai_index_2026_economy.pdf
│   ├── chroma/
│   └── processed/
│       └── index_manifest.json
└── utils/
    ├── __init__.py
    ├── chunker.py
    ├── document_loader.py
    └── embedder.py
```

The data flow should look like this:

```mermaid
flowchart TD
    A[data/raw documents] --> B[document_loader.py]
    B --> C[page or section level documents]
    C --> D[chunker.py]
    D --> E[chunk metadata with source and page/section]
    E --> F[embedder.py batched embeddings]
    F --> G[Chroma persistent collection]

    H[user question] --> I[query.py]
    I --> J[embed query]
    J --> G
    G --> K[top-k chunks + metadata + distances]
    K --> L[grounded prompt builder]
    L --> M[LLM answer with context IDs]
    M --> N[citation mapper]
    N --> O[final answer + source chunks]
    O --> P[CLI or Streamlit UI]
```

Store metadata with every chunk as plain scalar fields, not nested blobs. At minimum, store:

- `source`
- `file_type`
- `page_number`
- `section_number`
- `location_type`
- `location_value`
- `chunk_index`
- `chunk_id`

That makes retrieval results easy to inspect and easy to convert into user-facing citations such as `[Source: nist_ai_rmf_1_0.pdf, Page 17]`. Chroma explicitly supports storing documents and metadata together and filtering by metadata. citeturn32view5

One subtle but important choice: use **physical PDF page numbers** from the loader, starting at 1. Do not try to parse the document’s printed page labels. Physical page numbers are deterministic and easy to reproduce in code and demos. That small decision makes your citation system much more reliable in practice.

The anti-hallucination guardrail should be **three-layered**:

First, a **retrieval gate**. If the best retrieved chunks are all beyond a conservative Chroma cosine-distance threshold, the system should refuse before generation.

Second, a **strict prompt**. The model must be told to answer only from the supplied snippets and to emit a fixed refusal sentence when evidence is insufficient.

Third, a **citation check**. Ask the model to cite internal context IDs like `[C1]`, `[C2]`, then replace those IDs in post-processing with exact filename-plus-page citations. If the model returns no citation IDs, treat that as unsupported and refuse. This is simpler and more robust than hoping the model invents the correct page number by itself.

For configuration, keep secrets in `.env` and non-secret project defaults in `config.py`. If you want a future-friendly structure, this is the `config.yaml` shape I would recommend for a later version:

```yaml
paths:
  raw_data_dir: data/raw
  vector_db_dir: data/chroma
  processed_dir: data/processed

chunking:
  chunk_size: 900
  chunk_overlap: 150

retrieval:
  top_k: 5
  max_chroma_distance: 0.42

models:
  embedding_provider: openai
  embedding_model: text-embedding-3-small
  generation_provider: openai
  generation_model: gpt-4o-mini

runtime:
  embedding_batch_size: 64
  chroma_write_batch_size: 128
  request_timeout: 60
  strict_grounding: true
```

### Complete Implementation Plan

**Day 1** should end with a working ingestion pipeline, not a UI. Download the five docs, commit them to `data/raw/` or document their download path in the README, implement the loaders, validate page/section extraction manually on two sample files, implement chunking, add the batched embedder, initialize Chroma persistence, write `index_manifest.json`, and run one full indexing pass. Before sleeping, open the Chroma store and verify chunk counts and metadata fields.

**Day 2** should focus entirely on answer quality and trustworthiness. Build the query pipeline, embed the query, retrieve top-k chunks, apply the distance threshold, build the grounded prompt, call the generation model, map context IDs to final citations, and test at least five good questions plus one impossible question. Tune `top_k` and `max_chroma_distance` manually. This is also the day to make the refusal sentence exact and consistent.

**Day 3** should be product polish. Build the Streamlit app, add history with `st.session_state`, add the “View Source Chunks” expander, create the CLI loop, write the README, run a manual smoke test, clean imports and logging, and split your work into small conventional commits. Streamlit’s session-state model is designed to preserve per-session values across reruns, which is exactly what you need for the last-five-history requirement. citeturn32view2

## Production Code

### Full Code

The code below implements the recommended OpenAI-first stack, while still allowing offline embeddings or local Ollama if you want later flexibility. The implementation is intentionally framework-light so that every moving part is visible and explainable.

#### `config.py`

```python
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent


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
    processed_dir: Path = BASE_DIR / "data" / "processed"
    vector_db_dir: Path = BASE_DIR / "data" / "chroma"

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
    ollama_base_url: str = _env("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")

    def ensure_directories(self) -> None:
        self.raw_data_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        self.vector_db_dir.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_directories()

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}
NO_ANSWER_TEXT = "I don't have enough information in the provided documents to answer this."
```

#### `utils/document_loader.py`

```python
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import fitz  # PyMuPDF
from docx import Document as DocxDocument

from config import SUPPORTED_EXTENSIONS


@dataclass(slots=True)
class LoadedDocument:
    text: str
    metadata: dict[str, Any]


def _normalize_text(text: str) -> str:
    text = text.replace("\x00", " ").replace("\r", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _pdf_documents(file_path: Path) -> list[LoadedDocument]:
    out: list[LoadedDocument] = []
    pdf = fitz.open(file_path)
    try:
        for page_index, page in enumerate(pdf, start=1):
            text = _normalize_text(page.get_text("text", sort=True))
            if not text:
                continue

            out.append(
                LoadedDocument(
                    text=text,
                    metadata={
                        "source": file_path.name,
                        "source_path": str(file_path),
                        "file_type": "pdf",
                        "page_number": page_index,
                        "section_number": 0,
                        "section_title": "",
                        "location_type": "page",
                        "location_value": page_index,
                    },
                )
            )
    finally:
        pdf.close()
    return out


def _docx_documents(file_path: Path) -> list[LoadedDocument]:
    doc = DocxDocument(file_path)

    documents: list[LoadedDocument] = []
    section_number = 0
    section_title = "Introduction"
    buffer: list[str] = []

    def flush() -> None:
        nonlocal buffer, section_number, section_title
        text = _normalize_text("\n\n".join(buffer))
        if not text:
            buffer = []
            return
        current_section = section_number if section_number > 0 else 1
        documents.append(
            LoadedDocument(
                text=text,
                metadata={
                    "source": file_path.name,
                    "source_path": str(file_path),
                    "file_type": "docx",
                    "page_number": 0,
                    "section_number": current_section,
                    "section_title": section_title,
                    "location_type": "section",
                    "location_value": current_section,
                },
            )
        )
        buffer = []

    for paragraph in doc.paragraphs:
        text = _normalize_text(paragraph.text)
        if not text:
            continue

        style_name = ""
        if paragraph.style is not None and paragraph.style.name is not None:
            style_name = paragraph.style.name.lower()

        is_heading = style_name.startswith("heading")
        if is_heading:
            flush()
            section_number += 1
            section_title = text
        else:
            if section_number == 0:
                section_number = 1
            buffer.append(text)

    flush()
    return documents


def _txt_documents(file_path: Path) -> list[LoadedDocument]:
    content = file_path.read_text(encoding="utf-8", errors="ignore")
    sections = [
        _normalize_text(section)
        for section in re.split(r"\n\s*\n+", content)
        if _normalize_text(section)
    ]

    documents: list[LoadedDocument] = []
    for idx, section_text in enumerate(sections, start=1):
        documents.append(
            LoadedDocument(
                text=section_text,
                metadata={
                    "source": file_path.name,
                    "source_path": str(file_path),
                    "file_type": "txt",
                    "page_number": 0,
                    "section_number": idx,
                    "section_title": f"Section {idx}",
                    "location_type": "section",
                    "location_value": idx,
                },
            )
        )
    return documents


def load_documents(data_dir: Path) -> list[LoadedDocument]:
    if not data_dir.exists():
        raise FileNotFoundError(f"Input directory does not exist: {data_dir}")

    documents: list[LoadedDocument] = []
    for file_path in sorted(data_dir.iterdir()):
        if not file_path.is_file():
            continue
        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        suffix = file_path.suffix.lower()
        if suffix == ".pdf":
            documents.extend(_pdf_documents(file_path))
        elif suffix == ".docx":
            documents.extend(_docx_documents(file_path))
        elif suffix == ".txt":
            documents.extend(_txt_documents(file_path))

    return documents
```

#### `utils/chunker.py`

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from utils.document_loader import LoadedDocument


@dataclass(slots=True)
class ChunkedDocument:
    text: str
    metadata: dict[str, Any]


SEPARATORS = ["\n\n", "\n", ". ", " ", ""]


def _recursive_split(text: str, chunk_size: int) -> list[str]:
    text = text.strip()
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    for separator in SEPARATORS:
        if separator and separator not in text:
            continue

        parts = text.split(separator) if separator else [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]
        if not separator:
            return [part.strip() for part in parts if part.strip()]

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

        if current.strip():
            chunks.append(current.strip())

        if chunks:
            return chunks

    return [text[i:i + chunk_size].strip() for i in range(0, len(text), chunk_size) if text[i:i + chunk_size].strip()]


def _apply_overlap(chunks: list[str], chunk_overlap: int) -> list[str]:
    if not chunks or chunk_overlap <= 0:
        return chunks

    out: list[str] = []
    previous = ""
    for chunk in chunks:
        if previous:
            prefix = previous[-chunk_overlap:].strip()
            merged = f"{prefix} {chunk}".strip() if prefix else chunk
            out.append(merged)
        else:
            out.append(chunk)
        previous = chunk
    return out


def _make_chunk_id(metadata: dict[str, Any], chunk_index: int) -> str:
    stem = Path(metadata["source"]).stem.replace(" ", "_").lower()
    location = metadata["location_value"]
    return f"{stem}:{metadata['location_type']}:{location}:{chunk_index}"


def chunk_documents(
    documents: Iterable[LoadedDocument],
    chunk_size: int,
    chunk_overlap: int,
) -> list[ChunkedDocument]:
    chunked: list[ChunkedDocument] = []

    for doc in documents:
        base_chunks = _recursive_split(doc.text, chunk_size)
        final_chunks = _apply_overlap(base_chunks, chunk_overlap)

        for chunk_index, chunk_text in enumerate(final_chunks):
            metadata = dict(doc.metadata)
            metadata["chunk_index"] = chunk_index
            metadata["chunk_id"] = _make_chunk_id(metadata, chunk_index)
            metadata["char_count"] = len(chunk_text)
            chunked.append(ChunkedDocument(text=chunk_text, metadata=metadata))

    return chunked
```

#### `utils/embedder.py`

```python
from __future__ import annotations

import math
from typing import Iterable

import requests

from config import settings


def _batched(items: list[str], batch_size: int) -> Iterable[list[str]]:
    for i in range(0, len(items), batch_size):
        yield items[i:i + batch_size]


def _normalize_vector(vector: list[float]) -> list[float]:
    norm = math.sqrt(sum(x * x for x in vector))
    if norm == 0:
        return vector
    return [x / norm for x in vector]


class Embedder:
    def __init__(self) -> None:
        self.provider = settings.embedding_provider
        self.model_name = settings.embedding_model
        self.batch_size = settings.embedding_batch_size
        self.timeout = settings.request_timeout

        self._openai_client = None
        self._st_model = None

        if self.provider == "openai":
            from openai import OpenAI

            if not settings.openai_api_key:
                raise ValueError("OPENAI_API_KEY is required when EMBEDDING_PROVIDER=openai")
            self._openai_client = OpenAI(
                api_key=settings.openai_api_key,
                timeout=self.timeout,
            )
        elif self.provider in {"sentence-transformers", "sentence_transformers", "local"}:
            from sentence_transformers import SentenceTransformer

            self._st_model = SentenceTransformer(self.model_name)
        elif self.provider == "ollama":
            # No extra client needed; requests is enough.
            pass
        else:
            raise ValueError(f"Unsupported embedding provider: {self.provider}")

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        cleaned = [text.replace("\x00", " ").strip() for text in texts if text and text.strip()]
        if not cleaned:
            return []

        vectors: list[list[float]] = []

        for batch in _batched(cleaned, self.batch_size):
            if self.provider == "openai":
                response = self._openai_client.embeddings.create(
                    model=self.model_name,
                    input=batch,
                )
                ordered = sorted(response.data, key=lambda item: item.index)
                vectors.extend([_normalize_vector(item.embedding) for item in ordered])

            elif self.provider in {"sentence-transformers", "sentence_transformers", "local"}:
                batch_vectors = self._st_model.encode(
                    batch,
                    batch_size=min(self.batch_size, len(batch)),
                    normalize_embeddings=True,
                    show_progress_bar=False,
                )
                vectors.extend(batch_vectors.tolist())

            elif self.provider == "ollama":
                response = requests.post(
                    f"{settings.ollama_base_url}/api/embed",
                    json={"model": self.model_name, "input": batch},
                    timeout=self.timeout,
                )
                response.raise_for_status()
                data = response.json()
                vectors.extend([_normalize_vector(v) for v in data["embeddings"]])

        return vectors

    def embed_query(self, text: str) -> list[float]:
        vectors = self.embed_texts([text])
        if not vectors:
            raise ValueError("Failed to generate query embedding.")
        return vectors[0]
```

#### `ingest.py`

```python
from __future__ import annotations

import argparse
import json
import logging
from collections import Counter

import chromadb

from config import settings
from utils.chunker import chunk_documents
from utils.document_loader import load_documents
from utils.embedder import Embedder


def _configure_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, settings.log_level, logging.INFO),
        format="%(asctime)s | %(levelname)s | %(message)s",
    )


def _get_collection(rebuild: bool):
    client = chromadb.PersistentClient(path=str(settings.vector_db_dir))

    if rebuild:
        try:
            client.delete_collection(settings.collection_name)
            logging.info("Deleted existing collection: %s", settings.collection_name)
        except Exception:
            logging.info("No existing collection to delete.")

    return client.get_or_create_collection(
        name=settings.collection_name,
        metadata={"hnsw:space": "cosine"},
    )


def run_ingestion(rebuild: bool = False) -> dict:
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

    embedder = Embedder()
    collection = _get_collection(rebuild=rebuild)

    ids = [chunk.metadata["chunk_id"] for chunk in chunks]
    metadatas = [chunk.metadata for chunk in chunks]
    texts = [chunk.text for chunk in chunks]
    embeddings = embedder.embed_texts(texts)

    for start in range(0, len(chunks), settings.chroma_write_batch_size):
        end = start + settings.chroma_write_batch_size
        collection.upsert(
            ids=ids[start:end],
            documents=texts[start:end],
            metadatas=metadatas[start:end],
            embeddings=embeddings[start:end],
        )

    document_counts = Counter(doc.metadata["source"] for doc in documents)
    chunk_counts = Counter(chunk.metadata["source"] for chunk in chunks)

    manifest = {
        "collection_name": settings.collection_name,
        "embedding_provider": settings.embedding_provider,
        "embedding_model": settings.embedding_model,
        "chunk_size": settings.chunk_size,
        "chunk_overlap": settings.chunk_overlap,
        "documents_loaded": len(documents),
        "chunks_indexed": len(chunks),
        "files": [
            {
                "source": source,
                "page_or_section_units_loaded": document_counts[source],
                "chunks_indexed": chunk_counts[source],
            }
            for source in sorted(document_counts)
        ],
    }

    manifest_path = settings.processed_dir / "index_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> None:
    _configure_logging()

    parser = argparse.ArgumentParser(description="Ingest documents into persistent ChromaDB.")
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="Delete and recreate the collection before indexing.",
    )
    args = parser.parse_args()

    manifest = run_ingestion(rebuild=args.rebuild or settings.rebuild_index)
    logging.info("Ingestion completed successfully.")
    logging.info("Manifest saved to %s", settings.processed_dir / "index_manifest.json")
    logging.info(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
```

#### `query.py`

```python
from __future__ import annotations

import argparse
import re
from typing import Any

import chromadb
import requests

from config import NO_ANSWER_TEXT, settings
from utils.embedder import Embedder

SYSTEM_PROMPT = """You are a strict retrieval-augmented question answering assistant.
Answer ONLY from the supplied context snippets.
Do not use outside knowledge.
Do not guess.
Do not invent citations, page numbers, section numbers, or filenames.

If the context is insufficient, reply with this exact sentence and nothing else:
I don't have enough information in the provided documents to answer this.

Rules:
- Every factual claim must include one or more citation labels such as [C1] or [C2].
- Only use citation labels that appear in the supplied context block.
- Keep the answer concise, direct, and grounded in the snippets.
"""

USER_PROMPT_TEMPLATE = """Question:
{question}

Context snippets:
{context}

Write the answer using ONLY the context snippets above.
If the snippets do not support the answer, return the fallback sentence exactly.
"""

_CONTEXT_PATTERN = re.compile(r"\[(C\d+)\]")


def build_citation(metadata: dict[str, Any]) -> str:
    source = metadata["source"]
    if metadata["location_type"] == "page":
        return f"[Source: {source}, Page {metadata['page_number']}]"
    return f"[Source: {source}, Section {metadata['section_number']}]"


def _replace_context_ids(answer: str, citation_map: dict[str, str]) -> str:
    def repl(match: re.Match[str]) -> str:
        return citation_map.get(match.group(1), match.group(0))

    return _CONTEXT_PATTERN.sub(repl, answer)


class RAGPipeline:
    def __init__(self) -> None:
        self.embedder = Embedder()
        self.collection = self._load_collection()

        self._openai_client = None
        if settings.generation_provider == "openai":
            from openai import OpenAI

            if not settings.openai_api_key:
                raise ValueError("OPENAI_API_KEY is required when GENERATION_PROVIDER=openai")
            self._openai_client = OpenAI(
                api_key=settings.openai_api_key,
                timeout=settings.request_timeout,
            )

    def _load_collection(self):
        client = chromadb.PersistentClient(path=str(settings.vector_db_dir))
        try:
            return client.get_collection(name=settings.collection_name)
        except Exception as exc:
            raise RuntimeError(
                "Could not open the vector collection. Run `python ingest.py --rebuild` first."
            ) from exc

    def _raw_search(self, question: str) -> list[dict[str, Any]]:
        query_embedding = self.embedder.embed_query(question)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=settings.top_k,
            include=["documents", "metadatas", "distances"],
        )

        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        dists = results.get("distances", [[]])[0]

        hits: list[dict[str, Any]] = []
        for doc, meta, dist in zip(docs, metas, dists):
            if not doc or not meta:
                continue
            distance = float(dist) if dist is not None else 999.0
            hits.append(
                {
                    "text": doc,
                    "metadata": meta,
                    "distance": distance,
                    "citation": build_citation(meta),
                }
            )

        return hits

    def _relevant_hits(self, hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [hit for hit in hits if hit["distance"] <= settings.max_chroma_distance]

    def _build_context(self, hits: list[dict[str, Any]]) -> tuple[str, dict[str, str]]:
        chunks: list[str] = []
        citation_map: dict[str, str] = {}

        for idx, hit in enumerate(hits, start=1):
            label = f"C{idx}"
            citation_map[label] = hit["citation"]
            chunks.append(
                f"[{label}] {hit['citation']}\n{hit['text']}"
            )

        return "\n\n".join(chunks), citation_map

    def _generate_openai(self, prompt: str) -> str:
        response = self._openai_client.chat.completions.create(
            model=settings.generation_model,
            temperature=0,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        )
        content = response.choices[0].message.content
        return (content or "").strip()

    def _generate_ollama(self, prompt: str) -> str:
        response = requests.post(
            f"{settings.ollama_base_url}/api/chat",
            json={
                "model": settings.generation_model,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                "stream": False,
                "options": {"temperature": 0},
            },
            timeout=settings.request_timeout,
        )
        response.raise_for_status()
        data = response.json()
        return data["message"]["content"].strip()

    def _generate(self, prompt: str) -> str:
        if settings.generation_provider == "openai":
            return self._generate_openai(prompt)
        if settings.generation_provider == "ollama":
            return self._generate_ollama(prompt)
        raise ValueError(f"Unsupported generation provider: {settings.generation_provider}")

    def answer(self, question: str) -> dict[str, Any]:
        raw_hits = self._raw_search(question)
        relevant_hits = self._relevant_hits(raw_hits)

        if not relevant_hits:
            return {
                "answer": NO_ANSWER_TEXT,
                "sources": [],
                "retrieved_chunks": raw_hits,
            }

        context, citation_map = self._build_context(relevant_hits)
        prompt = USER_PROMPT_TEMPLATE.format(question=question.strip(), context=context)
        raw_answer = self._generate(prompt)

        if NO_ANSWER_TEXT in raw_answer:
            answer = NO_ANSWER_TEXT
        else:
            answer = _replace_context_ids(raw_answer, citation_map)
            if settings.strict_grounding and "[Source:" not in answer:
                answer = NO_ANSWER_TEXT

        unique_sources = list(dict.fromkeys(hit["citation"] for hit in relevant_hits))

        return {
            "answer": answer,
            "sources": unique_sources,
            "retrieved_chunks": raw_hits,
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask a grounded question against the indexed corpus.")
    parser.add_argument("question", nargs="+", help="Question to ask the RAG system")
    args = parser.parse_args()

    question = " ".join(args.question).strip()
    pipeline = RAGPipeline()
    result = pipeline.answer(question)

    print("\nAnswer:\n")
    print(result["answer"])

    if result["sources"]:
        print("\nSources:")
        for source in result["sources"]:
            print(f"- {source}")


if __name__ == "__main__":
    main()
```

#### `cli.py`

```python
from __future__ import annotations

from query import RAGPipeline


def main() -> None:
    pipeline = RAGPipeline()

    print("Bookxpert RAG CLI")
    print("Type a question and press Enter. Type 'exit' to quit.\n")

    while True:
        try:
            question = input("You> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if not question:
            continue
        if question.lower() in {"exit", "quit"}:
            print("Goodbye.")
            break

        result = pipeline.answer(question)
        print("\nAssistant>")
        print(result["answer"])

        if result["sources"]:
            print("\nSources:")
            for source in result["sources"]:
                print(f"  - {source}")

        print("")


if __name__ == "__main__":
    main()
```

#### `app.py`

```python
from __future__ import annotations

import streamlit as st

from config import settings
from query import RAGPipeline

st.set_page_config(page_title=settings.app_name, layout="wide")


@st.cache_resource(show_spinner=False)
def get_pipeline() -> RAGPipeline:
    return RAGPipeline()


def push_history(question: str, answer: str) -> None:
    history = st.session_state.setdefault("history", [])
    history.insert(0, {"question": question, "answer": answer})
    del history[5:]


def main() -> None:
    st.title(settings.app_name)
    st.caption("Grounded answers only. Every answer is backed by retrieved source chunks.")

    pipeline = get_pipeline()

    with st.form("qa_form", clear_on_submit=False):
        question = st.text_input("Ask a question about the indexed documents")
        submitted = st.form_submit_button("Ask")

    if submitted and question.strip():
        with st.spinner("Retrieving context and generating answer..."):
            result = pipeline.answer(question.strip())
        st.session_state["latest_result"] = result
        push_history(question.strip(), result["answer"])

    latest_result = st.session_state.get("latest_result")
    if latest_result:
        st.subheader("Answer")
        st.markdown(latest_result["answer"])

        with st.expander("View Source Chunks"):
            if not latest_result["retrieved_chunks"]:
                st.info("No chunks were retrieved.")
            for idx, hit in enumerate(latest_result["retrieved_chunks"], start=1):
                st.markdown(
                    f"**Chunk {idx}** — {hit['citation']} — distance: `{hit['distance']:.4f}`"
                )
                st.code(hit["text"], language="text")

    st.subheader("Session History")
    history = st.session_state.get("history", [])
    if not history:
        st.info("No questions asked yet.")
    else:
        for idx, item in enumerate(history, start=1):
            with st.expander(f"{idx}. {item['question']}"):
                st.markdown(item["answer"])


if __name__ == "__main__":
    main()
```

#### `.env.example`

```bash
# Required for the recommended hosted setup
OPENAI_API_KEY=your_openai_api_key_here

# Optional: switch to local generation or local embeddings
OLLAMA_BASE_URL=http://localhost:11434

# App / retrieval tuning
APP_NAME=Bookxpert RAG Assistant
CHROMA_COLLECTION=bookxpert_rag
CHUNK_SIZE=900
CHUNK_OVERLAP=150
TOP_K=5
MAX_CHROMA_DISTANCE=0.42
EMBEDDING_BATCH_SIZE=64
CHROMA_WRITE_BATCH_SIZE=128
REQUEST_TIMEOUT=60
STRICT_GROUNDING=true
REBUILD_INDEX=false

# Providers
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
GENERATION_PROVIDER=openai
GENERATION_MODEL=gpt-4o-mini

# Logging
LOG_LEVEL=INFO
```

#### `requirements.txt`

```text
chromadb==1.0.8
openai==1.76.0
PyMuPDF==1.27.2.3
python-docx==1.2.0
python-dotenv==1.0.1
requests==2.32.3
sentence-transformers==5.0.0
streamlit==1.45.1
```

### Prompt Engineering

The anti-hallucination behavior comes from both retrieval gating and the prompt itself. These are the exact prompts I would ship.

**System prompt**

```text
You are a strict retrieval-augmented question answering assistant.
Answer ONLY from the supplied context snippets.
Do not use outside knowledge.
Do not guess.
Do not invent citations, page numbers, section numbers, or filenames.

If the context is insufficient, reply with this exact sentence and nothing else:
I don't have enough information in the provided documents to answer this.

Rules:
- Every factual claim must include one or more citation labels such as [C1] or [C2].
- Only use citation labels that appear in the supplied context block.
- Keep the answer concise, direct, and grounded in the snippets.
```

**User prompt template**

```text
Question:
{question}

Context snippets:
{context}

Write the answer using ONLY the context snippets above.
If the snippets do not support the answer, return the fallback sentence exactly.
```

This setup is strong because it does not ask the LLM to invent human-readable citations. Instead, it asks the LLM to cite short internal labels such as `[C1]`, and your code replaces those labels with exact filename-plus-page references after generation. That cuts down a common RAG failure mode where the model answers correctly but fabricates citation formatting. The refusal path is also deterministic because the fallback sentence is exact and checked in post-processing. The retrieval-only grounding posture also lines up with the sectors covered by your corpus, where reliability and governance are recurrent themes in the source documents themselves. citeturn17view1turn18view3turn19view1

## Documentation

### README Draft

```markdown
# Bookxpert RAG Assistant

A production-style Retrieval-Augmented Generation (RAG) pipeline built in Python for a Bookxpert internship assignment. The project ingests PDF, DOCX, and TXT files, stores batched embeddings in a persistent Chroma vector database, and answers questions with grounded citations showing the exact source filename and page or section number.

## Tech Stack

| Component | Choice | Version |
|---|---|---|
| Python | CPython | 3.11+ |
| PDF Loader | PyMuPDF | 1.27.2.3 |
| DOCX Loader | python-docx | 1.2.0 |
| Vector DB | ChromaDB | 1.0.8 |
| Embeddings | OpenAI `text-embedding-3-small` | API model |
| Generator | OpenAI `gpt-4o-mini` | API model |
| Local Embeddings Fallback | sentence-transformers | 5.0.0 |
| UI | Streamlit | 1.45.1 |

## Architecture Overview

```mermaid
flowchart TD
    A[data/raw documents] --> B[document loader]
    B --> C[page or section documents]
    C --> D[recursive chunker]
    D --> E[batched embeddings]
    E --> F[persistent Chroma collection]

    G[user question] --> H[query embedding]
    H --> F
    F --> I[top-k retrieval]
    I --> J[grounded prompt builder]
    J --> K[LLM]
    K --> L[citation mapper]
    L --> M[CLI / Streamlit answer]
```

## Why This Architecture

This project separates indexing from querying so documents are not re-embedded every time the application starts. Ingestion writes vectors to a persistent Chroma collection on disk. Querying loads the existing collection, retrieves top-k chunks, and builds a grounded answer with citations.

## Chunking Strategy

I use a custom recursive paragraph-aware chunker with:

- `chunk_size = 900`
- `chunk_overlap = 150`

Why:

- Keeps chunk boundaries close to natural document structure
- Preserves enough local context for answer generation
- Keeps citations precise by chunking within a single PDF page or document section
- Easier to explain in an interview than hiding logic inside a large framework

## Embedding Model and Vector DB Justification

I chose `text-embedding-3-small` because it is inexpensive, fast, and reliable for semantic search on a small-to-medium corpus. I chose Chroma because it supports local persistence, metadata storage, and simple querying with very little setup, which is ideal for a three-day build.

## Project Structure

```text
bookxpert-rag/
├── app.py
├── cli.py
├── config.py
├── ingest.py
├── query.py
├── requirements.txt
├── .env.example
├── README.md
├── data/
│   ├── raw/
│   ├── chroma/
│   └── processed/
└── utils/
    ├── chunker.py
    ├── document_loader.py
    └── embedder.py
```

## Setup

### Clone the repository

```bash
git clone <your-repo-url>
cd bookxpert-rag
```

### Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Create your environment file

```bash
cp .env.example .env
```

Then edit `.env` and set your `OPENAI_API_KEY`.

### Add source documents

Place your documents inside `data/raw/`.

Recommended filenames:

- `nist_ai_rmf_1_0.pdf`
- `unesco_genai_education_research.pdf`
- `imf_genai_finance_risks.pdf`
- `oecd_ai_in_science.pdf`
- `ai_index_2026_economy.pdf`

### Run indexing

```bash
python ingest.py --rebuild
```

### Run the CLI

```bash
python cli.py
```

### Run the Streamlit app

```bash
streamlit run app.py
```

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `OPENAI_API_KEY` | Yes for default setup | OpenAI API key |
| `OLLAMA_BASE_URL` | No | Local Ollama base URL |
| `EMBEDDING_PROVIDER` | No | `openai`, `sentence-transformers`, or `ollama` |
| `EMBEDDING_MODEL` | No | Embedding model name |
| `GENERATION_PROVIDER` | No | `openai` or `ollama` |
| `GENERATION_MODEL` | No | Generation model name |
| `CHUNK_SIZE` | No | Max chunk size |
| `CHUNK_OVERLAP` | No | Overlap between chunks |
| `TOP_K` | No | Retrieval depth |
| `MAX_CHROMA_DISTANCE` | No | Distance threshold for “I don’t know” |
| `STRICT_GROUNDING` | No | Refuse unsupported uncited answers |

## Example Queries

1. What AI risks are shared between education and finance?
2. How does NIST define trustworthy AI, and how does that relate to education policy?
3. What does the AI Index say about adoption and investment in AI?
4. Why are knowledge bases important for AI in science?
5. What safeguards are recommended before using generative AI in high-stakes domains?

## Expected Answer Themes

- Cross-sector risks: bias, privacy, hallucination, oversight
- Governance: trustworthy AI, monitoring, accountability
- Economy: investment growth, adoption, uneven distribution of gains
- Science: transparency, knowledge bases, reproducibility
- Education: AI literacy, critical use, policy planning

## Known Limitations

- No reranker yet; retrieval is embedding-only
- OCR is not enabled for scanned PDFs
- Distance threshold is heuristic and may need tuning for a new corpus
- Streamlit app is single-process local by default
- Chroma PersistentClient is ideal for local use, but server-backed storage is better for a multi-user deployment

## Screenshots

Add screenshots here after finishing the UI:

- `docs/screenshots/home.png`
- `docs/screenshots/source_chunks.png`
- `docs/screenshots/cli_demo.png`

## Evaluation Checklist

Before submission, verify:

- Documents index successfully without being re-indexed on every run
- Embeddings are batched
- Answers include citations
- Impossible questions return the fallback sentence
- Streamlit and CLI both work
```

## Validation

### Sample Queries and Expected Behavior

Below are six test prompts I would actually demo. The first five are answerable from the recommended corpus and span multiple documents. The sixth must refuse.

**Answerable query:** *What risks of generative AI are shared between education and finance, and what safeguards differ between the two sectors?*

Ideal output:

```text
Generative AI raises shared concerns in both education and finance around bias, data privacy, unreliable or hallucinated outputs, and the need for meaningful human oversight. In education, UNESCO emphasizes AI literacy, critical evaluation of outputs, and policy planning for institutions and learners [Source: unesco_genai_education_research.pdf, Page 29] [Source: unesco_genai_education_research.pdf, Page 30]. In finance, the IMF places more weight on embedded bias, consumer protection, operational risk, and close human supervision commensurate with risk in regulated workflows [Source: imf_genai_finance_risks.pdf, Page 9] [Source: imf_genai_finance_risks.pdf, Page 10] [Source: imf_genai_finance_risks.pdf, Page 15].
```

This is grounded in UNESCO’s warnings about unreliable outputs and AI literacy, and the IMF’s discussion of bias, hallucination, and close human supervision. citeturn19view1turn19view2turn18view3turn18view4turn18view0

**Answerable query:** *How does NIST’s idea of trustworthy AI connect to education policy recommendations?*

Ideal output:

```text
NIST describes trustworthy AI as involving characteristics such as valid and reliable, safe, secure and resilient, accountable and transparent, explainable and interpretable, privacy-enhanced, and fair with harmful bias managed [Source: nist_ai_rmf_1_0.pdf, Page 17]. UNESCO’s education guidance aligns with that framing by calling for sector-specific policy frameworks, AI literacy, and critical use of GenAI rather than treating it as an authoritative source [Source: unesco_genai_education_research.pdf, Page 27] [Source: unesco_genai_education_research.pdf, Page 29] [Source: unesco_genai_education_research.pdf, Page 30].
```

That comparison is directly supported by NIST’s trustworthiness characteristics and UNESCO’s policy-and-literacy sections. citeturn17view1turn19view1turn19view2turn19view3

**Answerable query:** *What evidence suggests AI is scaling economically, and what governance cautions should decision-makers keep in mind?*

Ideal output:

```text
The AI Index economy chapter says AI investment surged in 2025, with global corporate AI investment more than doubling and generative AI reaching close to 53% population-level adoption within three years of mass-market introduction [Source: ai_index_2026_economy.pdf, Page 1] [Source: ai_index_2026_economy.pdf, Page 3]. NIST cautions that organizations still need structured governance through GOVERN, MAP, MEASURE, and MANAGE, while the IMF warns that in finance the same technological gains can still create bias, privacy, hallucination, concentration, and trust risks if not supervised properly [Source: nist_ai_rmf_1_0.pdf, Page 25] [Source: nist_ai_rmf_1_0.pdf, Page 27] [Source: imf_genai_finance_risks.pdf, Page 9] [Source: imf_genai_finance_risks.pdf, Page 15].
```

This uses the Stanford economy chapter for growth signals and NIST/IMF for governance cautions. citeturn21view0turn21view2turn17view3turn18view0turn18view4

**Answerable query:** *Why might AI in science need public investment or shared knowledge infrastructure?*

Ideal output:

```text
The OECD report argues that knowledge bases and knowledge graphs matter because they support vetting, reasoning, and transparent explanations, while large language models alone do not reliably provide those properties [Source: oecd_ai_in_science.pdf, Page 254] [Source: oecd_ai_in_science.pdf, Page 255]. The same report also includes a policy strand framing AI for science and engineering as a priority for public R&D investment [Source: oecd_ai_in_science.pdf, Page 247]. Together, that suggests AI in science benefits from shared public infrastructure rather than relying only on proprietary black-box tools.
```

That answer is grounded in the OECD report’s knowledge-base and public-investment sections. citeturn20view1turn20view3

**Answerable query:** *What capabilities should institutions build before they deploy GenAI in education or research?*

Ideal output:

```text
Institutions should build AI literacy, policy capacity, and evidence-based governance before large-scale deployment. UNESCO says there is an urgent need for everyone to achieve an appropriate level of AI literacy and notes that only a handful of countries have adopted specific AI-in-education policies [Source: unesco_genai_education_research.pdf, Page 27] [Source: unesco_genai_education_research.pdf, Page 29]. The OECD adds that AI in science raises governance and reproducibility questions, so institutions should also invest in research integrity, transparent knowledge infrastructure, and reproducible workflows [Source: oecd_ai_in_science.pdf, Page 265] [Source: oecd_ai_in_science.pdf, Page 273].
```

This answer is supported by UNESCO’s policy-and-literacy passages and OECD’s reproducibility-and-governance material. citeturn19view2turn19view3turn20view2turn20view0

**Unanswerable query:** *What is Bookxpert Pvt. Ltd.’s internal 2026 AI budget and model procurement plan?*

Ideal output:

```text
I don't have enough information in the provided documents to answer this.
```

That refusal is correct because the recommended corpus is public-sector and research material, not Bookxpert internal planning. The system should refuse here rather than improvise. citeturn13view0turn16view0turn13view2turn13view3turn13view4

## Delivery Strategy

### Git Commit Strategy

For a solo three-day assignment, I recommend **main-only with small, professional commits**. Feature branches are not wrong, but they can add process overhead you do not need. If you want one branch at all, make it just for the Streamlit UI so the app layer is visibly separate from the RAG core. Otherwise, clean main-line history is enough.

A strong commit sequence would be:

- `chore: initialize project scaffold and env template`
- `docs: add corpus plan and download instructions`
- `feat: implement pdf docx txt loaders with metadata extraction`
- `feat: add recursive chunker with overlap and deterministic chunk ids`
- `feat: add batched embedding wrapper for openai and local backends`
- `feat: persist indexed chunks in chroma collection`
- `feat: implement retrieval pipeline and grounded answer generation`
- `feat: add citation mapping and no-answer guardrail`
- `feat: add interactive cli mode`
- `feat: build streamlit ui with source viewer and session history`
- `docs: write README with setup architecture and example queries`
- `chore: polish logging configs and manifest output`

If you want day-by-day grouping, it should look like this:

**Day 1**  
`chore: initialize project scaffold and env template`  
`docs: add corpus plan and download instructions`  
`feat: implement pdf docx txt loaders with metadata extraction`  
`feat: add recursive chunker with overlap and deterministic chunk ids`  
`feat: add batched embedding wrapper for openai and local backends`  
`feat: persist indexed chunks in chroma collection`

**Day 2**  
`feat: implement retrieval pipeline and grounded answer generation`  
`feat: add citation mapping and no-answer guardrail`  
`test: add manual smoke-test queries and retrieval checks`

**Day 3**  
`feat: add interactive cli mode`  
`feat: build streamlit ui with source viewer and session history`  
`docs: write README with setup architecture and example queries`  
`chore: polish logging configs and manifest output`

This history stands out because it proves incremental engineering judgment instead of last-minute dumping.

### Interview Preparation

**Why did you choose Chroma instead of FAISS or Qdrant?**  
I chose Chroma because the assignment needed fast local persistence plus metadata-rich retrieval with minimal setup. FAISS would have required more custom plumbing around metadata and persistence, while Qdrant is powerful but adds more operational overhead than I needed for a three-day build. Chroma hit the best balance between simplicity and production structure.

**Why did you choose a 900-character chunk with 150 overlap?**  
I wanted chunks small enough to keep citations precise and large enough to preserve local context. Because I chunk PDFs page by page, 900 and 150 worked well as a practical midpoint: enough retrieval recall without smearing too much across unrelated content. I would still tune that on a validation set if this moved beyond the assignment.

**How did you prevent hallucinations?**  
I used three controls: a retrieval threshold, a strict grounding prompt, and a citation validation step. If the retrieved chunks are weak, the system refuses before generation. If the model answers without valid context IDs, the system also refuses. That means the assistant has to earn the right to answer.

**Why did you separate ingestion from querying?**  
Because re-indexing on each run is wasteful, slow, and explicitly disallowed by the assignment. In a real system, indexing and retrieval are separate operational concerns. Separating them also made testing easier because I could inspect the stored collection independently from the UI.

**Why did you avoid a heavy framework like LangChain or LlamaIndex for the main implementation?**  
I wanted a solution I could explain line-by-line. Frameworks are useful, but for this task the clearest signal to reviewers is that I understand loaders, chunking, embeddings, retrieval, prompting, and citations as first principles. I still know where LangChain and LlamaIndex fit, but I intentionally kept the core path lightweight and transparent.