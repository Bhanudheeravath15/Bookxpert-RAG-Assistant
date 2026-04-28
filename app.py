from __future__ import annotations

from pathlib import Path
import sys

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from rag_assistant.config import settings
from rag_assistant.pipeline import RAGPipeline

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

    with st.sidebar:
        st.subheader("Retrieval Settings")
        st.write(f"Top-k: `{settings.top_k}`")
        st.write(f"Distance threshold: `{settings.max_chroma_distance}`")
        st.write(f"Embedding model: `{settings.embedding_model}`")
        st.write(f"Generation model: `{settings.generation_model}`")

    pipeline = get_pipeline()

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
