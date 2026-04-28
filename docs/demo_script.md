# Loom Demo Script

## Target Length

Aim for 4 to 6 minutes.

## Flow

1. Open the repository root and show the folder structure.
2. Briefly explain `src/rag_assistant`, `data/raw`, `data/processed`, `tests`, and the entrypoints `ingest.py`, `cli.py`, and `app.py`.
3. Run `python3 ingest.py --rebuild`.
4. Point out that indexing is separate from querying and that the Chroma store persists to disk.
5. Open `data/processed/index_manifest.json` and show chunk counts plus file hashes.
6. Start the CLI or Streamlit app.
7. Ask these five answerable questions:
   - What governance practices does NIST recommend before deploying AI in regulated workflows?
   - What risks of generative AI matter most for finance and accounting teams?
   - How do SME digitalisation barriers connect to AI adoption and resilience?
   - What does the AI Index say about AI adoption and investment trends in the economy?
   - How are accounting and finance professionals expected to evolve during digital transformation?
8. Ask one unanswerable question:
   - What is Bookxpert Pvt. Ltd.'s internal 2026 AI budget and procurement plan?
9. Show the retrieved source chunks and distances for at least two answers.
10. Explain one technical decision:
    - Chroma was chosen for persistent local storage with metadata.
    - Chunking uses a paragraph-first recursive strategy with overlap to keep citations precise.

## Final Talking Points

- Embeddings are batched rather than sent one chunk at a time.
- The bot only answers from retrieved context and refuses unsupported questions.
- The corpus was chosen to match Bookxpert’s accounting, finance, compliance, and MSME context.

