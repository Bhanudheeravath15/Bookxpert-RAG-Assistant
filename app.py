from __future__ import annotations

from pathlib import Path
import sys

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from rag_assistant.config import settings
from rag_assistant.pipeline import RAGPipeline

st.set_page_config(page_title=settings.app_name, layout="wide")

_DEFAULT_OPENAI_API_KEY = settings.openai_api_key
_DEFAULT_GROQ_API_KEY = settings.groq_api_key


@st.cache_resource(show_spinner=False)
def get_pipeline(version: int) -> RAGPipeline:
    return RAGPipeline()


def push_history(question: str, answer: str) -> None:
    history = st.session_state.setdefault("history", [])
    history.insert(0, {"question": question, "answer": answer})
    del history[5:]


def _refresh_pipeline() -> None:
    get_pipeline.clear()
    st.session_state["pipeline_version"] = st.session_state.get("pipeline_version", 0) + 1
    st.session_state.pop("latest_result", None)


def _apply_runtime_keys(openai_api_key: str, groq_api_key: str) -> None:
    settings.openai_api_key = openai_api_key.strip() or _DEFAULT_OPENAI_API_KEY
    settings.groq_api_key = groq_api_key.strip() or _DEFAULT_GROQ_API_KEY
    _refresh_pipeline()


def _reset_runtime_keys() -> None:
    settings.openai_api_key = _DEFAULT_OPENAI_API_KEY
    settings.groq_api_key = _DEFAULT_GROQ_API_KEY
    st.session_state["ui_openai_api_key"] = ""
    st.session_state["ui_groq_api_key"] = ""
    _refresh_pipeline()


def _key_status(session_value: str, env_value: str) -> str:
    if session_value.strip():
        return "Using the key entered in this session."
    if env_value:
        return "Using the key loaded from `.env`."
    return "No key available yet."


def _missing_setup_items() -> list[str]:
    missing: list[str] = []
    if settings.embedding_provider == "openai" and not settings.openai_api_key:
        missing.append("OpenAI API key for embeddings")
    if settings.generation_provider == "openai" and not settings.openai_api_key:
        missing.append("OpenAI API key for generation")
    if settings.generation_provider == "groq" and not settings.groq_api_key:
        missing.append("Groq API key for generation")
    return missing


def main() -> None:
    st.session_state.setdefault("pipeline_version", 0)
    st.session_state.setdefault("ui_openai_api_key", "")
    st.session_state.setdefault("ui_groq_api_key", "")

    st.title(settings.app_name)
    st.caption("Grounded answers only. Every answer is backed by retrieved source chunks.")

    with st.sidebar:
        st.subheader("Provider Setup")
        st.caption(
            "Keys entered here stay only in this Streamlit session. "
            "They are not written to `.env` or saved in git."
        )
        st.write(f"Embedding provider: `{settings.embedding_provider}`")
        st.write(f"Generation provider: `{settings.generation_provider}`")

        openai_api_key = st.text_input(
            "OpenAI API key",
            type="password",
            key="ui_openai_api_key",
            placeholder="Paste only if this session needs OpenAI",
        )
        st.caption(_key_status(openai_api_key, _DEFAULT_OPENAI_API_KEY))

        groq_api_key = st.text_input(
            "Groq API key",
            type="password",
            key="ui_groq_api_key",
            placeholder="Paste only if this session needs Groq",
        )
        st.caption(_key_status(groq_api_key, _DEFAULT_GROQ_API_KEY))

        apply_column, reset_column = st.columns(2)
        if apply_column.button("Apply Keys", use_container_width=True):
            _apply_runtime_keys(openai_api_key, groq_api_key)
            st.session_state["provider_message"] = "Runtime API keys applied for this session."
        if reset_column.button("Use .env", use_container_width=True):
            _reset_runtime_keys()
            st.session_state["provider_message"] = "Reverted to the keys from `.env`."

        provider_message = st.session_state.pop("provider_message", None)
        if provider_message:
            st.success(provider_message)

        st.divider()
        st.subheader("Retrieval Settings")
        st.write(f"Top-k: `{settings.top_k}`")
        st.write(f"Distance threshold: `{settings.max_chroma_distance}`")
        st.write(f"Embedding model: `{settings.embedding_model}`")
        st.write(f"Generation model: `{settings.generation_model}`")

    missing_setup_items = _missing_setup_items()
    if missing_setup_items:
        st.warning(
            "Complete the provider setup in the sidebar before asking questions. "
            f"Missing: {', '.join(missing_setup_items)}."
        )
        st.info(
            "If you prefer the file-based setup, you can still add the same keys to `.env` and reload the app."
        )
        return

    try:
        pipeline = get_pipeline(st.session_state["pipeline_version"])
    except Exception as exc:
        st.error(str(exc))
        st.info(
            "If the error is about the vector collection, run `python3 ingest.py --rebuild` first. "
            "If it is about a provider, add the needed API key in the sidebar or in `.env`."
        )
        return

    with st.form("qa_form", clear_on_submit=False):
        question = st.text_input("Ask a question about the indexed documents")
        submitted = st.form_submit_button("Ask")

    if submitted and question.strip():
        with st.spinner("Retrieving context and generating answer..."):
            result = pipeline.answer(question.strip())
        st.session_state["latest_result"] = result
        push_history(question.strip(), result.answer)

    latest_result = st.session_state.get("latest_result")
    if latest_result:
        st.subheader("Answer")
        st.markdown(latest_result.answer)

        if latest_result.sources:
            st.subheader("Sources")
            for source in latest_result.sources:
                st.markdown(f"- {source}")

        with st.expander("Retrieval Inspector", expanded=True):
            if not latest_result.retrieved_chunks:
                st.info("No chunks were retrieved.")
            for index, hit in enumerate(latest_result.retrieved_chunks, start=1):
                st.markdown(
                    f"**Chunk {index}** | {hit.citation} | distance=`{hit.distance:.4f}`"
                )
                st.code(hit.text, language="text")

    st.subheader("Session History")
    history = st.session_state.get("history", [])
    if not history:
        st.info("No questions asked yet.")
    else:
        for index, item in enumerate(history, start=1):
            with st.expander(f"{index}. {item['question']}"):
                st.markdown(item["answer"])


if __name__ == "__main__":
    main()
