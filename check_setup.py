from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from openai import OpenAI

from rag_assistant.config import SUPPORTED_EXTENSIONS, settings
from rag_assistant.embeddings import EmbeddingClient
from rag_assistant.loaders import load_documents
from rag_assistant.prompts import SYSTEM_PROMPT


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

    print("Checking embedding provider with a tiny request...")
    try:
        client = EmbeddingClient()
        vectors = client.embed_texts(["health check"])
        print(f"Embedding check: OK ({len(vectors)} vector batch)")
    except Exception as exc:
        print("Embedding check: FAILED")
        print(str(exc))
        return 1

    print("")

    if settings.generation_provider in {"openai", "groq"}:
        print(f"Checking {settings.generation_provider} generation access with a tiny request...")
        try:
            if settings.generation_provider == "openai":
                client = OpenAI(
                    api_key=settings.openai_api_key,
                    timeout=settings.request_timeout,
                )
            else:
                client = OpenAI(
                    api_key=settings.groq_api_key,
                    base_url=settings.groq_base_url,
                    timeout=settings.request_timeout,
                )

            response = client.chat.completions.create(
                model=settings.generation_model,
                temperature=0,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": "Reply with the word READY."},
                ],
            )
            content = (response.choices[0].message.content or "").strip()
            print(f"Generation check: OK ({content[:80]})")
        except Exception as exc:
            print("Generation check: FAILED")
            print(str(exc))
            return 1
    else:
        print("Skipping hosted generation check because GENERATION_PROVIDER is not openai or groq.")

    print("")
    print("Preflight passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
