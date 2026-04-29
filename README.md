# Bookxpert RAG Assistant

Bookxpert RAG Assistant is a Python 3.11+ Retrieval-Augmented Generation (RAG) project built for the AI Internship assignment: a basic document Q&A bot that works over a small local knowledge base. It ingests finance, compliance, governance, and SME-focused documents, stores batched embeddings in a persistent Chroma vector database, retrieves the most relevant chunks for a user question, and generates grounded answers with explicit citations back to the source file and page or section.

The project is intentionally implemented from scratch with lightweight components instead of hiding the pipeline behind a large framework. That makes the design easier to explain in an interview and keeps every major RAG step visible: ingestion, chunking, embedding, persistence, retrieval, prompt construction, citation mapping, and refusal when the corpus does not support the answer.

## Public Repository

GitHub URL: `https://github.com/Bhanudheeravath15/Bookxpert-RAG-Assistant.git`

## Assignment Goal

This repository satisfies the required workflow for the assessment:

- Ingest 4 to 5 non-trivial documents from a local folder
- Support PDF ingestion, plus TXT and DOCX as bonus formats
- Chunk documents with overlap and metadata
- Embed chunks in batches
- Persist embeddings in a vector database
- Retrieve configurable top-k chunks for each question
- Generate grounded answers with citations
- Provide both a CLI loop and a Streamlit UI

## Key Features

- Clean local ingestion from `data/raw/`
- PDF, TXT, and DOCX support
- Header, footer, repeated-title, and page-number cleanup where possible
- Paragraph-first recursive chunking with overlap
- Stable chunk IDs and per-chunk metadata
- Persistent Chroma collection on disk
- Strict grounded prompting with citation post-processing
- Explicit refusal for unsupported questions
- Interactive CLI and Streamlit UI
- Streamlit sidebar option for session-only OpenAI or Groq API keys
- Index manifest with file hashes and chunk counts
- Free local testing path using ONNX embeddings plus Groq generation

## Tech Stack

Tested locally with Python `3.12`. The code is designed for Python `3.11+`.

| Layer | Choice | Version / Model | Why it is used |
|---|---|---|---|
| Language | Python | 3.11+ | Assignment requirement |
| PDF parsing | PyMuPDF | 1.26.5 | Fast local PDF text extraction |
| DOCX parsing | python-docx | 1.2.0 | Bonus multi-format support |
| Environment loading | python-dotenv | 1.1.1 | Local secret management |
| Vector database | ChromaDB | 1.2.2 | Persistent local vector store with metadata |
| Hosted embeddings | OpenAI SDK | 2.6.1 | Default assignment-friendly embedding path |
| Default embedding model | OpenAI | `text-embedding-3-small` | Strong semantic search with batched API calls |
| Free local embeddings | Chroma ONNX MiniLM | built-in | No OpenAI billing needed for testing |
| Optional local embeddings | sentence-transformers | 5.1.1 | Offline experimentation |
| Hosted generation | OpenAI / Groq | `gpt-4o-mini` or `llama-3.1-8b-instant` | Answer generation |
| Optional local generation | Ollama HTTP API | user-managed | Fully local fallback |
| Web UI | Streamlit | 1.50.0 | Simple local UI for demoing retrieved chunks |
| Testing | pytest | 8.4.2 | Loader, chunking, and pipeline helper validation |

## Knowledge Base

The corpus is intentionally aligned with Bookxpert’s accounting, compliance, AI governance, and SME context.

| File | Format | Size / Length | Topic |
|---|---|---|---|
| `nist_ai_rmf_1_0.pdf` | PDF | 48 pages | AI risk governance and trustworthy AI |
| `imf_genai_finance_risks.pdf` | PDF | 24 pages | Generative AI risks in financial systems |
| `ai_index_2026_economy.pdf` | PDF | 60 pages | AI adoption, investment, and economic trends |
| `oecd_sme_digitalisation_2024.pdf` | PDF | 63 pages | SME digitalisation, resilience, and barriers |
| `ifac_digital_transformation_finance_professionals.txt` | TXT | 2,535 words | Digital transformation and evolving finance roles |

All source files live in [data/raw](/home/madhu/KIttu/data/raw).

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
    F --> J[retrieval + ranking]
    J --> K[grounded prompt]
    K --> L[LLM answer with internal context labels]
    L --> M[citation mapping]
    M --> N[CLI / Streamlit output]
```

### Indexing Pipeline

1. Load documents from `data/raw/`
2. Convert each file into page-level or section-level units
3. Clean extracted text and attach metadata
4. Split each unit into overlapped chunks
5. Embed chunks in batches
6. Upsert chunks and metadata into persistent Chroma storage
7. Write `data/processed/index_manifest.json` with corpus statistics and file hashes

### Query Pipeline

1. Accept a user question from CLI or Streamlit
2. Embed the query
3. Retrieve a candidate set from Chroma
4. Deduplicate, rank, and filter chunks by relevance and distance
5. Build a strict grounded prompt from retrieved context
6. Generate an answer using only that context
7. Replace internal labels like `[C1]` with final citations like `[Source: file.pdf, Page 27]`
8. Refuse if the context is insufficient or if the answer is not properly grounded

## Project Structure

```text
Bookxpert-RAG-Assistant/
├── app.py
├── cli.py
├── ingest.py
├── check_setup.py
├── requirements.txt
├── requirements-optional.txt
├── .env.example
├── README.md
├── data/
│   ├── raw/
│   ├── chroma/
│   └── processed/
├── docs/
│   └── demo_script.md
├── scripts/
│   └── create_submission_zip.sh
├── src/
│   └── rag_assistant/
│       ├── chunking.py
│       ├── config.py
│       ├── embeddings.py
│       ├── loaders.py
│       ├── models.py
│       ├── pipeline.py
│       ├── prompts.py
│       └── store.py
└── tests/
```

## Chunking Strategy

This project uses a custom paragraph-first recursive chunker with:

- `CHUNK_SIZE = 900`
- `CHUNK_OVERLAP = 150`

### Why this strategy

- It preserves paragraph and sentence boundaries better than a naive fixed-width splitter.
- It keeps chunk boundaries inside a single page or section, which makes citations easier to trust.
- It carries some trailing context into the next chunk to reduce boundary-loss during retrieval.
- It is simple enough to explain clearly during an interview.

### How it works

The chunker attempts to split in this order:

1. Double newline
2. Single newline
3. Sentence boundary using `. `
4. Clause boundary using `; `
5. Space
6. Raw character fallback

Implementation: [chunking.py](/home/madhu/KIttu/src/rag_assistant/chunking.py)

## Embedding Model And Vector Database

### Default assignment path

- Embeddings: OpenAI `text-embedding-3-small`
- Generation: OpenAI `gpt-4o-mini`
- Vector DB: ChromaDB persistent collection

### Why these choices

- `text-embedding-3-small` is strong, inexpensive, and supports clean batched embedding requests.
- ChromaDB is easy to persist locally, stores metadata well, and is lightweight enough for a short assignment.
- The indexing step is separate from querying, so the app does not rebuild vectors every time it starts.

### Included fallback paths

- Free testing: local ONNX embeddings + Groq generation
- Fully local embedding fallback: `sentence-transformers`
- Fully local generation fallback: Ollama

Important note: for the official assignment explanation, present OpenAI or Ollama as the primary accepted generation path. Groq support is included as an extra low-cost development/testing option.

## Grounding And Citation Strategy

The assistant is designed to avoid answering from model memory when the corpus does not support a claim.

- Every retrieved chunk receives a stable internal label such as `[C1]`
- The prompt instructs the model to use only those labels
- After generation, internal labels are converted into human-readable citations
- If the answer does not contain valid mapped citations, the pipeline falls back to the refusal message
- If retrieval does not produce relevant evidence, the pipeline returns:

`I don't have enough information in the provided documents to answer this.`

Implementation:

- Prompt rules: [prompts.py](/home/madhu/KIttu/src/rag_assistant/prompts.py)
- Retrieval and citation mapping: [pipeline.py](/home/madhu/KIttu/src/rag_assistant/pipeline.py)

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/Bhanudheeravath15/Bookxpert-RAG-Assistant.git
cd Bookxpert-RAG-Assistant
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

### 4. Create your environment file

```bash
cp .env.example .env
```

### 5. Choose a provider configuration

#### Option A: Default OpenAI path

```bash
OPENAI_API_KEY=your_openai_api_key_here
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
GENERATION_PROVIDER=openai
GENERATION_MODEL=gpt-4o-mini
```

#### Option B: Free testing path

```bash
GROQ_API_KEY=your_groq_api_key_here
EMBEDDING_PROVIDER=onnx
EMBEDDING_MODEL=all-MiniLM-L6-v2
GENERATION_PROVIDER=groq
GENERATION_MODEL=llama-3.1-8b-instant
```

#### Option C: Local Ollama path

```bash
OLLAMA_BASE_URL=http://localhost:11434
EMBEDDING_PROVIDER=ollama
EMBEDDING_MODEL=nomic-embed-text
GENERATION_PROVIDER=ollama
GENERATION_MODEL=llama3.1
```

### 6. Run the preflight check

```bash
python3 check_setup.py
```

This verifies:

- corpus visibility
- provider configuration
- embedding connectivity
- hosted generation connectivity when applicable

### 7. Build the vector index

```bash
python3 ingest.py --rebuild
```

The index is stored persistently in `data/chroma/`.

### 8. Run the CLI

```bash
python3 cli.py
```

One-shot example:

```bash
python3 cli.py "What risks of generative AI matter most for finance and accounting teams?"
```

### 9. Run the Streamlit UI

```bash
streamlit run app.py
```

The Streamlit sidebar includes a `Provider Setup` section where you can paste an OpenAI or Groq API key for the current session without editing `.env`. Those sidebar keys are not written to disk.

## Environment Variables

| Variable | Required | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | Required for OpenAI mode | Hosted embeddings and/or generation |
| `GROQ_API_KEY` | Required for Groq mode | Free hosted generation path |
| `GROQ_BASE_URL` | Optional | Groq OpenAI-compatible endpoint |
| `OLLAMA_BASE_URL` | Optional | Local Ollama server URL |
| `APP_NAME` | Optional | UI and CLI display name |
| `CHROMA_COLLECTION` | Optional | Collection name in Chroma |
| `CHUNK_SIZE` | Optional | Chunk length in characters |
| `CHUNK_OVERLAP` | Optional | Overlap between chunks |
| `TOP_K` | Optional | Number of chunks retrieved for each question |
| `MAX_CHROMA_DISTANCE` | Optional | Distance threshold used for filtering |
| `EMBEDDING_PROVIDER` | Optional | `openai`, `onnx`, `sentence-transformers`, or `ollama` |
| `EMBEDDING_MODEL` | Optional | Embedding model name |
| `GENERATION_PROVIDER` | Optional | `openai`, `groq`, or `ollama` |
| `GENERATION_MODEL` | Optional | Generation model name |
| `EMBEDDING_BATCH_SIZE` | Optional | Embedding request batch size |
| `CHROMA_WRITE_BATCH_SIZE` | Optional | Upsert batch size for Chroma |
| `REQUEST_TIMEOUT` | Optional | Network timeout in seconds |
| `STRICT_GROUNDING` | Optional | Reject uncited answers when `true` |
| `REBUILD_INDEX` | Optional | Rebuild collection by default when `true` |
| `LOG_LEVEL` | Optional | Logging level |

The Streamlit UI can temporarily override `OPENAI_API_KEY` or `GROQ_API_KEY` for the current browser session. That override is only in memory and is not persisted back into `.env`.

## Example Queries

| Query | Expected answer theme |
|---|---|
| What governance practices does NIST recommend before deploying AI in regulated workflows? | Governance, controls, accountability, monitoring, stakeholder processes |
| What risks of generative AI are especially relevant to finance and accounting teams? | Bias, explainability, misinformation, systemic risk, oversight |
| How do SME digitalisation barriers relate to AI adoption and operational resilience? | Skills gaps, infrastructure constraints, cost barriers, resilience benefits |
| What does the AI Index say about AI adoption and investment trends in the economy? | Corporate investment growth, faster adoption, commercial signals |
| How should accounting or finance professionals adapt their role during digital transformation? | Shift from routine work to controls, analytics, process ownership, digital collaboration |
| What is Bookxpert Pvt. Ltd.'s internal 2026 AI budget and procurement plan? | Must refuse because the corpus does not contain internal company data |

The same six-question evaluation set is stored in [evaluation_queries.json](/home/madhu/KIttu/data/processed/evaluation_queries.json).

## Validation And Testing

### Unit tests

```bash
pytest
```

Current tests cover:

- PDF loader cleanup and page tracking
- TXT and DOCX section loading
- repeated short-header removal in TXT
- chunk overlap behavior
- citation mapping and retrieval helper behavior

### Ingestion validation

After indexing, the project writes:

- `data/processed/index_manifest.json`

The manifest includes:

- file hashes
- file sizes
- number of page/section units loaded
- number of chunks indexed
- embedding and generation configuration used for the index

## Assignment Coverage Checklist

| Requirement | Status | Where it is implemented |
|---|---|---|
| Load local documents | Done | [loaders.py](/home/madhu/KIttu/src/rag_assistant/loaders.py) |
| Support PDF | Done | [loaders.py](/home/madhu/KIttu/src/rag_assistant/loaders.py:65) |
| Bonus TXT/DOCX support | Done | [loaders.py](/home/madhu/KIttu/src/rag_assistant/loaders.py:106), [loaders.py](/home/madhu/KIttu/src/rag_assistant/loaders.py:157) |
| Clean extraction with header/footer/page cleanup | Done | [loaders.py](/home/madhu/KIttu/src/rag_assistant/loaders.py:34), [loaders.py](/home/madhu/KIttu/src/rag_assistant/loaders.py:52), [loaders.py](/home/madhu/KIttu/src/rag_assistant/loaders.py:166) |
| Chunking with overlap | Done | [chunking.py](/home/madhu/KIttu/src/rag_assistant/chunking.py:11), [chunking.py](/home/madhu/KIttu/src/rag_assistant/chunking.py:61) |
| Chunk metadata with source and page/section | Done | [loaders.py](/home/madhu/KIttu/src/rag_assistant/loaders.py:90), [chunking.py](/home/madhu/KIttu/src/rag_assistant/chunking.py:99) |
| Batched embeddings | Done | [embeddings.py](/home/madhu/KIttu/src/rag_assistant/embeddings.py:37), [embeddings.py](/home/madhu/KIttu/src/rag_assistant/embeddings.py:93) |
| Persistent vector database | Done | [store.py](/home/madhu/KIttu/src/rag_assistant/store.py:26) |
| Separate indexing and querying | Done | [ingest.py](/home/madhu/KIttu/ingest.py), [pipeline.py](/home/madhu/KIttu/src/rag_assistant/pipeline.py) |
| Configurable top-k retrieval | Done | [config.py](/home/madhu/KIttu/src/rag_assistant/config.py), [pipeline.py](/home/madhu/KIttu/src/rag_assistant/pipeline.py:108) |
| Grounded answer generation with citations | Done | [prompts.py](/home/madhu/KIttu/src/rag_assistant/prompts.py), [pipeline.py](/home/madhu/KIttu/src/rag_assistant/pipeline.py:262) |
| Refusal when unsupported | Done | [prompts.py](/home/madhu/KIttu/src/rag_assistant/prompts.py:11), [pipeline.py](/home/madhu/KIttu/src/rag_assistant/pipeline.py:255) |
| Interactive command-line loop | Done | [cli.py](/home/madhu/KIttu/cli.py) |
| Simple web UI | Done | [app.py](/home/madhu/KIttu/app.py) |
| Show answer and retrieved source chunks | Done | [cli.py](/home/madhu/KIttu/cli.py:15), [app.py](/home/madhu/KIttu/app.py:60) |

## Known Limitations

- Retrieval is embedding-based and does not use a dedicated reranker.
- OCR is not enabled, so scanned PDFs are outside the intended scope.
- The distance threshold is heuristic and may need retuning for a different corpus.
- The IFAC source is stored as cleaned TXT extracted from a public PDF to demonstrate non-PDF ingestion.
- The Streamlit app is a local demo interface, not a deployed multi-user product.

## Screen Recording Checklist

Use [demo_script.md](/home/madhu/KIttu/docs/demo_script.md) as the recording guide. The demo should include:

- project folder structure
- live indexing with `python3 ingest.py --rebuild`
- CLI or Streamlit startup
- at least five answerable questions
- one unanswerable question
- visible citations and retrieved source chunks
- one brief technical design explanation

For the smoothest demo, prefer the Streamlit UI because it shows the retrieval inspector clearly on screen.

## Submission Checklist

Before sending the final submission:

1. Push this repository to the public GitHub URL above.
2. Run `python3 check_setup.py`.
3. Run `python3 ingest.py --rebuild`.
4. Run either `python3 cli.py` or `streamlit run app.py`.
5. Record the 3 to 8 minute Loom or MP4 demo.
6. Regenerate the zip bundle with:

```bash
bash scripts/create_submission_zip.sh
```

7. Verify the archive does not contain `.env`, `.git`, `.venv`, or `data/chroma/`.

## Notes

- Secrets are kept out of version control with `.env`.
- The repository intentionally uses multiple focused commits rather than one giant commit.
- `deep-research-report.md` and `Claude.md` were used as local planning references while implementing the final codebase.
