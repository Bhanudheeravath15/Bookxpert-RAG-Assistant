from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from rag_assistant.pipeline import RAGPipeline


def _format_chunk_text(text: str) -> str:
    return text.strip() if text.strip() else "[empty chunk]"


def _print_result(result) -> None:
    print("\nAssistant>\n")
    print(result.answer)

    if result.sources:
        print("\nSources:")
        for source in result.sources:
            print(f"- {source}")

    if result.retrieved_chunks:
        print("\nRetrieved chunks:")
        for index, hit in enumerate(result.retrieved_chunks, start=1):
            print(f"{index}. {hit.citation} | distance={hit.distance:.4f}")
            print(_format_chunk_text(hit.text))
            print("")


def interactive_loop() -> None:
    pipeline = RAGPipeline()
    print("Bookxpert RAG CLI")
    print("Ask a question. Type 'exit' or 'quit' to stop.\n")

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
        _print_result(result)
        print("")


def main() -> None:
    parser = argparse.ArgumentParser(description="Interactive CLI for the Bookxpert RAG assistant.")
    parser.add_argument("question", nargs="*", help="Optional one-shot question")
    args = parser.parse_args()

    if args.question:
        pipeline = RAGPipeline()
        result = pipeline.answer(" ".join(args.question).strip())
        _print_result(result)
        return

    interactive_loop()


if __name__ == "__main__":
    main()
