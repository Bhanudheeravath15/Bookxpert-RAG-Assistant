from __future__ import annotations

import math
from typing import Iterable

import requests
from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2

from rag_assistant.config import settings


def _format_provider_error(exc: Exception, service_label: str, provider_role: str) -> RuntimeError:
    message = str(exc)
    lowered = message.lower()

    if "insufficient_quota" in lowered or "exceeded your current quota" in lowered:
        return RuntimeError(
            f"{service_label} {provider_role} request failed because the API key has no usable quota. "
            f"Add billing/credits to the {service_label} project tied to this key, or switch providers."
        )

    if "429" in lowered or "rate limit" in lowered:
        return RuntimeError(
            f"{service_label} {provider_role} request was rate-limited. Wait a bit and retry, or lower "
            "the request volume."
        )

    if "401" in lowered or "invalid api key" in lowered or "authentication" in lowered:
        return RuntimeError(
            f"{service_label} {provider_role} request failed due to authentication. Re-check the API key "
            "for that provider in your `.env` file."
        )

    return RuntimeError(f"{service_label} {provider_role} request failed: {exc}")


def _batched(items: list[str], batch_size: int) -> Iterable[list[str]]:
    for index in range(0, len(items), batch_size):
        yield items[index : index + batch_size]


def _normalize_vector(vector: list[float]) -> list[float]:
    norm = math.sqrt(sum(value * value for value in vector))
    if norm == 0:
        return vector
    return [value / norm for value in vector]


class EmbeddingClient:
    def __init__(self) -> None:
        self.provider = settings.embedding_provider
        self.model_name = settings.embedding_model
        self.batch_size = settings.embedding_batch_size
        self.timeout = settings.request_timeout

        self._openai_client = None
        self._sentence_model = None
        self._onnx_embedder = None

        if self.provider == "openai":
            from openai import OpenAI

            if not settings.openai_api_key:
                raise ValueError("OPENAI_API_KEY is required when EMBEDDING_PROVIDER=openai")
            self._openai_client = OpenAI(
                api_key=settings.openai_api_key,
                timeout=self.timeout,
            )
        elif self.provider in {"onnx", "chroma-onnx", "chroma_onnx"}:
            self._onnx_embedder = ONNXMiniLM_L6_V2()
        elif self.provider in {"sentence-transformers", "sentence_transformers", "local"}:
            try:
                from sentence_transformers import SentenceTransformer
            except ModuleNotFoundError as exc:
                raise RuntimeError(
                    "EMBEDDING_PROVIDER=sentence-transformers requires the optional dependency. "
                    "Run `pip install -r requirements-optional.txt`, or switch to "
                    "EMBEDDING_PROVIDER=onnx for the built-in local ONNX path."
                ) from exc

            self._sentence_model = SentenceTransformer(self.model_name)
        elif self.provider == "ollama":
            pass
        else:
            raise ValueError(f"Unsupported embedding provider: {self.provider}")

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        cleaned = [text.replace("\x00", " ").strip() for text in texts]
        if not cleaned or any(not text for text in cleaned):
            raise ValueError("Embeddings require non-empty text inputs.")

        vectors: list[list[float]] = []
        for batch in _batched(cleaned, self.batch_size):
            if self.provider == "openai":
                try:
                    response = self._openai_client.embeddings.create(
                        model=self.model_name,
                        input=batch,
                    )
                except Exception as exc:
                    raise _format_provider_error(exc, "OpenAI", "embedding") from exc
                ordered = sorted(response.data, key=lambda item: item.index)
                vectors.extend([_normalize_vector(item.embedding) for item in ordered])
            elif self.provider in {"onnx", "chroma-onnx", "chroma_onnx"}:
                vectors.extend(self._onnx_embedder(batch))
            elif self.provider in {"sentence-transformers", "sentence_transformers", "local"}:
                batch_vectors = self._sentence_model.encode(
                    batch,
                    batch_size=min(len(batch), self.batch_size),
                    normalize_embeddings=True,
                    show_progress_bar=False,
                )
                vectors.extend(batch_vectors.tolist())
            else:
                response = requests.post(
                    f"{settings.ollama_base_url}/api/embed",
                    json={"model": self.model_name, "input": batch},
                    timeout=self.timeout,
                )
                response.raise_for_status()
                payload = response.json()
                vectors.extend([_normalize_vector(vector) for vector in payload["embeddings"]])

        return vectors

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]
