from __future__ import annotations

import re
from typing import Any

import requests

from rag_assistant.config import NO_ANSWER_TEXT, settings
from rag_assistant.embeddings import EmbeddingClient, _format_provider_error
from rag_assistant.models import AnswerResult, RetrievedChunk
from rag_assistant.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from rag_assistant.store import VectorStore

_CONTEXT_ID_RE = re.compile(r"\[(C\d+)\]")


def build_citation(metadata: dict[str, Any]) -> str:
    source = metadata["source"]
    if metadata["location_type"] == "page":
        return f"[Source: {source}, Page {metadata['page_number']}]"

    section_title = str(metadata.get("section_title", "")).strip()
    if section_title and not section_title.lower().startswith("section "):
        return (
            f"[Source: {source}, Section {metadata['section_number']} - "
            f"{section_title}]"
        )
    return f"[Source: {source}, Section {metadata['section_number']}]"


def _replace_context_ids(answer: str, citation_map: dict[str, str]) -> str:
    def replace(match: re.Match[str]) -> str:
        return citation_map.get(match.group(1), match.group(0))

    return _CONTEXT_ID_RE.sub(replace, answer)


class RAGPipeline:
    def __init__(self) -> None:
        self.embedder = EmbeddingClient()
        self.store = VectorStore()
        self.collection = self.store.get_collection()

        self._chat_client = None
        if settings.generation_provider in {"openai", "groq"}:
            from openai import OpenAI

            if settings.generation_provider == "openai":
                if not settings.openai_api_key:
                    raise ValueError("OPENAI_API_KEY is required when GENERATION_PROVIDER=openai")
                self._chat_client = OpenAI(
                    api_key=settings.openai_api_key,
                    timeout=settings.request_timeout,
                )
            else:
                if not settings.groq_api_key:
                    raise ValueError("GROQ_API_KEY is required when GENERATION_PROVIDER=groq")
                self._chat_client = OpenAI(
                    api_key=settings.groq_api_key,
                    base_url=settings.groq_base_url,
                    timeout=settings.request_timeout,
                )

    def _raw_search(self, question: str) -> list[RetrievedChunk]:
        query_embedding = self.embedder.embed_query(question)
        payload = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=settings.top_k,
            include=["documents", "metadatas", "distances"],
        )

        hits: list[RetrievedChunk] = []
        documents = payload.get("documents", [[]])[0]
        metadatas = payload.get("metadatas", [[]])[0]
        distances = payload.get("distances", [[]])[0]

        for text, metadata, distance in zip(documents, metadatas, distances):
            if not text or not metadata:
                continue
            hits.append(
                RetrievedChunk(
                    text=text,
                    metadata=metadata,
                    distance=float(distance) if distance is not None else 999.0,
                    citation=build_citation(metadata),
                )
            )

        return hits

    def _relevant_hits(self, hits: list[RetrievedChunk]) -> list[RetrievedChunk]:
        return [hit for hit in hits if hit.distance <= settings.max_chroma_distance]

    def _build_context(self, hits: list[RetrievedChunk]) -> tuple[str, dict[str, str]]:
        snippets: list[str] = []
        citation_map: dict[str, str] = {}

        for index, hit in enumerate(hits, start=1):
            label = f"C{index}"
            citation_map[label] = hit.citation
            snippets.append(f"[{label}] {hit.citation}\n{hit.text}")

        return "\n\n".join(snippets), citation_map

    def _generate_hosted_chat(self, prompt: str) -> str:
        try:
            response = self._chat_client.chat.completions.create(
                model=settings.generation_model,
                temperature=0,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
            )
        except Exception as exc:
            label = "OpenAI" if settings.generation_provider == "openai" else "Groq"
            raise _format_provider_error(exc, label, "generation") from exc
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
        return response.json()["message"]["content"].strip()

    def _generate(self, prompt: str) -> str:
        if settings.generation_provider in {"openai", "groq"}:
            return self._generate_hosted_chat(prompt)
        if settings.generation_provider == "ollama":
            return self._generate_ollama(prompt)
        raise ValueError(f"Unsupported generation provider: {settings.generation_provider}")

    def answer(self, question: str) -> AnswerResult:
        raw_hits = self._raw_search(question)
        relevant_hits = self._relevant_hits(raw_hits)
        if not relevant_hits:
            return AnswerResult(
                answer=NO_ANSWER_TEXT,
                sources=[],
                retrieved_chunks=raw_hits,
            )

        context, citation_map = self._build_context(relevant_hits)
        prompt = USER_PROMPT_TEMPLATE.format(question=question.strip(), context=context)
        raw_answer = self._generate(prompt)

        if raw_answer == NO_ANSWER_TEXT or NO_ANSWER_TEXT in raw_answer:
            answer = NO_ANSWER_TEXT
        else:
            answer = _replace_context_ids(raw_answer, citation_map)
            if settings.strict_grounding and "[Source:" not in answer:
                answer = NO_ANSWER_TEXT

        sources = list(dict.fromkeys(hit.citation for hit in relevant_hits))
        return AnswerResult(answer=answer, sources=sources, retrieved_chunks=raw_hits)
