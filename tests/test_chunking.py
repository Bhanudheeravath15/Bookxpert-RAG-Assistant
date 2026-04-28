from __future__ import annotations

from rag_assistant.chunking import chunk_documents
from rag_assistant.models import LoadedDocument


def test_chunking_is_deterministic_and_overlaps() -> None:
    text = (
        "Paragraph one explains governance and controls in digital finance.\n\n"
        "Paragraph two adds retrieval details, embedding behavior, and review steps.\n\n"
        "Paragraph three reinforces the requirement for stable citations and overlap."
    )
    document = LoadedDocument(
        text=text,
        metadata={
            "source": "sample.txt",
            "source_path": "/tmp/sample.txt",
            "file_type": "txt",
            "page_number": 0,
            "section_number": 1,
            "section_title": "Section 1",
            "location_type": "section",
            "location_value": 1,
        },
    )

    chunks_a = chunk_documents([document], chunk_size=80, chunk_overlap=12)
    chunks_b = chunk_documents([document], chunk_size=80, chunk_overlap=12)

    assert len(chunks_a) > 1
    assert [chunk.metadata["chunk_id"] for chunk in chunks_a] == [
        chunk.metadata["chunk_id"] for chunk in chunks_b
    ]
    assert chunks_a[1].text.startswith(chunks_a[0].text[-12:].strip())
    assert all(chunk.metadata["location_value"] == 1 for chunk in chunks_a)

