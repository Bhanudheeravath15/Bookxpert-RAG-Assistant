from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from rag_assistant.config import SUPPORTED_EXTENSIONS, settings
from rag_assistant.embeddings import EmbeddingClient
from rag_assistant.loaders import load_documents


def main() -> int:
    print("Bookxpert RAG preflight")
    print("")

    raw_files = [
        path
        for path in sorted(settings.raw_data_dir.iterdir())
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    ]
    print(f"Corpus files: {len(raw_files)}")
    for path in raw_files:
        print(f"- {path.name}")

    documents = load_documents(settings.raw_data_dir)
    print(f"Loaded page/section units: {len(documents)}")
    print("")

    print("Provider configuration")
    print(f"- Embedding provider: {settings.embedding_provider}")
    print(f"- Embedding model: {settings.embedding_model}")
    print(f"- Generation provider: {settings.generation_provider}")
    print(f"- Generation model: {settings.generation_model}")
    print("")

    if settings.embedding_provider == "openai":
        print("Checking OpenAI embedding access with a tiny request...")
        try:
            client = EmbeddingClient()
            client.embed_texts(["health check"])
            print("OpenAI embedding check: OK")
        except Exception as exc:
            print(f"OpenAI embedding check: FAILED")
            print(str(exc))
            return 1
    else:
        print("Skipping OpenAI embedding check because EMBEDDING_PROVIDER is not openai.")

    print("")
    print("Preflight passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
