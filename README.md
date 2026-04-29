# Bookxpert RAG Assistant

A Bookxpert-focused Retrieval-Augmented Generation (RAG) assistant built in Python for the AI Internship assignment. It ingests a small finance, governance, compliance, and MSME-oriented document corpus, stores batched embeddings in a persistent Chroma vector database, and answers questions with grounded citations that point back to the exact file and page or section.

This project is designed to feel like a compact internal research assistant for an accounting and compliance business rather than a generic academic demo. The corpus and example queries intentionally emphasize AI governance, finance risk, digital adoption, and SME operations so the submission is closer to Bookxpert’s business context.

## Tech Stack

| Component | Choice | Version |
|---|---|---|
| Python | CPython | 3.12 |
| PDF Loader | PyMuPDF | 1.26.5 |
| DOCX Loader | python-docx | 1.2.0 |
| Environment Management | python-dotenv | 1.1.1 |
| Vector Database | ChromaDB | 1.2.2 |
| Hosted Embeddings | OpenAI `text-embedding-3-small` | API model |
| Hosted Generation | OpenAI `gpt-4o-mini` | API model |
| Hosted Generation Alternative | Groq OpenAI-compatible API | optional |
| Local Embeddings For Free Testing | Chroma ONNX MiniLM | built-in |
| Local Embedding Fallback | sentence-transformers | 5.1.1 optional |
| Local Generation Fallback | Ollama HTTP API | optional |
| Web UI | Streamlit | 1.50.0 |
| Test Runner | pytest | 8.4.2 |

## Architecture Overview

```mermaid
flowchart TD
    A[data/raw documents] --> B[loaders.py]
    B --> C[page or section units]
    C --> D[chunking.py]
    D --> E[batched embeddings]
    E --> F[persistent Chroma collection]

    G[user question] --> H[pipeline.py]
    H --> I[query embedding]
    I --> F
    F --> J[top-k retrieval]
    J --> K[grounded prompt]
    K --> L[LLM answer with context ids]
    L --> M[citation mapping]
    M --> N[CLI / Streamlit output]
```

## Why This Architecture

The project separates indexing from querying so the app does not re-embed documents every time it starts. `ingest.py` handles document loading, chunking, batching, embedding, and persistence. `cli.py` and `app.py` load the existing vector store, retrieve top-k chunks, and generate grounded answers with citation post-processing.

## Chunking Strategy

I use a custom recursive paragraph-first chunker with:

- `chunk_size = 900`
- `chunk_overlap = 150`

Why this choice:

- It keeps chunk boundaries close to natural paragraph and sentence boundaries.
- It preserves enough local context for answer generation while keeping citations precise.
- It operates inside a single page or section boundary, which makes source references easy to trust and reproduce.
- It is easier to explain in an interview than hiding the core logic inside a large framework.

## Embedding Model And Vector Database

I chose `text-embedding-3-small` because it is inexpensive, strong for semantic search, and supports batched inputs cleanly through the OpenAI embeddings API. I chose Chroma because it supports local persistence, metadata-rich retrieval, and a very lightweight setup, which is ideal for a short assignment where clarity matters as much as functionality.

The implementation also includes optional fallbacks:

- Local ONNX embeddings via Chroma for free testing without OpenAI billing
- Embeddings via `sentence-transformers` for offline experimentation after installing `requirements-optional.txt`
- Generation or embeddings via Ollama for fully local runs
- Generation via Groq using its OpenAI-compatible API endpoint

## Project Structure

```text
KIttu/
├── app.py
├── cli.py
├── ingest.py
├── requirements.txt
├── .env.example
├── README.md
├── data/
│   ├── raw/
│   ├── chroma/
│   └── processed/
├── docs/
├── scripts/
├── src/
│   └── rag_assistant/
└── tests/
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd KIttu
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Optional offline embedding support:

```bash
pip install -r requirements-optional.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Then edit `.env` and set the key(s) for the provider you want to use.

For free Groq-based testing, use:

```bash
GROQ_API_KEY=your_groq_key_here
EMBEDDING_PROVIDER=onnx
EMBEDDING_MODEL=all-MiniLM-L6-v2
GENERATION_PROVIDER=groq
GENERATION_MODEL=llama-3.1-8b-instant
```

For the original OpenAI path, use:

```bash
OPENAI_API_KEY=your_openai_key_here
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
GENERATION_PROVIDER=openai
GENERATION_MODEL=gpt-4o-mini
```

### 5. Add or verify source documents

The required documents live in `data/raw/`. At least one file is a PDF, and the current corpus is tuned toward finance, compliance, AI governance, and MSME digitalisation.

### 6. Run indexing

```bash
python3 ingest.py --rebuild
```

Optional preflight check before indexing:

```bash
python3 check_setup.py
```

### 7. Run the CLI

```bash
python3 cli.py
```

### 8. Run the Streamlit UI

```bash
streamlit run app.py
```

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `OPENAI_API_KEY` | Yes for default setup | API key for hosted embeddings and generation |
| `GROQ_API_KEY` | Yes for Groq testing | API key for Groq generation |
| `GROQ_BASE_URL` | No | Groq OpenAI-compatible base URL |
| `OLLAMA_BASE_URL` | No | Base URL for local Ollama server |
| `EMBEDDING_PROVIDER` | No | `openai`, `onnx`, `sentence-transformers`, or `ollama` |
| `EMBEDDING_MODEL` | No | Embedding model name |
| `GENERATION_PROVIDER` | No | `openai`, `groq`, or `ollama` |
| `GENERATION_MODEL` | No | Generation model name |
| `CHUNK_SIZE` | No | Chunk size in characters |
| `CHUNK_OVERLAP` | No | Overlap between chunks |
| `TOP_K` | No | Number of chunks retrieved per query |
| `MAX_CHROMA_DISTANCE` | No | Similarity cutoff for refusal |
| `STRICT_GROUNDING` | No | Reject answers without mapped citations |

## Knowledge Base

The corpus is deliberately aligned with Bookxpert’s accounting, finance, compliance, and MSME context:

- `nist_ai_rmf_1_0.pdf`
- `imf_genai_finance_risks.pdf`
- `ai_index_2026_economy.pdf`
- `oecd_sme_digitalisation_2024.pdf`
- `ifac_digital_transformation_finance_professionals.txt`

## Example Queries

1. What governance practices does NIST recommend before deploying AI in regulated workflows?
2. What risks of generative AI are especially relevant to finance and accounting teams?
3. How do SME digitalisation barriers relate to AI adoption and operational resilience?
4. What does the AI Index say about AI adoption and investment trends in the economy?
5. How should accounting or finance professionals adapt their role during digital transformation?

### Expected Answer Themes

- AI governance, accountability, and trustworthiness
- Finance-sector risk, human oversight, and operational controls
- SME digitalisation constraints, skills gaps, and resilience
- Market adoption, corporate investment, and AI commercialization
- Evolving roles of finance and accounting professionals

## Evaluation And Tuning

Default retrieval and grounding settings:

- `TOP_K = 5`
- `MAX_CHROMA_DISTANCE = 0.42`
- `CHUNK_SIZE = 900`
- `CHUNK_OVERLAP = 150`

The project includes a six-query manual evaluation set in `data/processed/evaluation_queries.json` covering five answerable questions and one intentionally unanswerable question.

### Recommended Groq Testing Configuration

If you want to avoid OpenAI billing while testing:

```bash
EMBEDDING_PROVIDER=onnx
EMBEDDING_MODEL=all-MiniLM-L6-v2
GENERATION_PROVIDER=groq
GENERATION_MODEL=llama-3.1-8b-instant
```

This uses local ONNX embeddings and Groq for answer generation.

## Known Limitations

- Retrieval is embedding-only and does not yet use a reranker.
- OCR is not enabled, so scanned PDFs are not handled well.
- The distance threshold is heuristic and may need retuning for a different corpus.
- The IFAC source is stored as cleaned TXT extracted from the public PDF so the repository demonstrates multi-format ingestion with one text document.
- The Streamlit app is a local single-user interface, not a multi-user deployed system.

## Screen Recording Checklist

The demo should show:

- Project folder structure
- Live indexing with `python3 ingest.py --rebuild`
- CLI or Streamlit querying flow
- At least five answerable cross-document questions
- One unanswerable question that returns the fallback sentence
- Retrieved chunks and citations visible for each answer
- One short explanation of a technical decision, such as Chroma or chunking

## Notes

- `deep-research-report.md` is the architecture research blueprint used to shape the implementation.
- `Claude.md` was used as a local workflow guide for planning, verification, and keeping the build explainable.
