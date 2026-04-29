from __future__ import annotations

from pathlib import Path

import fitz
from docx import Document as DocxDocument

from rag_assistant.loaders import load_documents


def _make_pdf(path: Path) -> None:
    pdf = fitz.open()
    try:
        page_texts = [
            "Body text for page one covering AI controls and reconciliation.",
            "Body text for page two covering audit trails and review logic.",
            "Body text for page three covering finance transformation and bots.",
        ]
        for page_number, body in enumerate(page_texts, start=1):
            page = pdf.new_page()
            page.insert_text((72, 72), "COMMON HEADER")
            page.insert_text((72, 120), body)
            page.insert_text((72, 760), str(page_number))
        pdf.save(path)
    finally:
        pdf.close()


def test_pdf_loader_strips_repeated_headers_and_tracks_pages(tmp_path: Path) -> None:
    pdf_path = tmp_path / "sample.pdf"
    _make_pdf(pdf_path)

    documents = load_documents(tmp_path)

    assert len(documents) == 3
    assert [doc.metadata["page_number"] for doc in documents] == [1, 2, 3]
    assert all("COMMON HEADER" not in doc.text for doc in documents)
    assert "Body text for page one" in documents[0].text


def test_txt_and_docx_loaders_create_sections(tmp_path: Path) -> None:
    txt_path = tmp_path / "sample.txt"
    txt_path.write_text(
        "Section A\nFirst paragraph.\n\nSection B\nSecond paragraph.",
        encoding="utf-8",
    )

    docx_path = tmp_path / "sample.docx"
    doc = DocxDocument()
    doc.add_heading("Overview", level=1)
    doc.add_paragraph("Accounting teams are evolving with automation.")
    doc.add_heading("Controls", level=1)
    doc.add_paragraph("Controls still matter in digital workflows.")
    doc.save(docx_path)

    documents = load_documents(tmp_path)
    txt_docs = [doc for doc in documents if doc.metadata["file_type"] == "txt"]
    docx_docs = [doc for doc in documents if doc.metadata["file_type"] == "docx"]

    assert len(txt_docs) == 2
    assert txt_docs[0].metadata["section_number"] == 1
    assert txt_docs[1].metadata["section_number"] == 2

    assert len(docx_docs) == 2
    assert docx_docs[0].metadata["section_title"] == "Overview"
    assert docx_docs[1].metadata["section_title"] == "Controls"


def test_txt_loader_drops_repeated_short_headers_and_page_numbers(tmp_path: Path) -> None:
    txt_path = tmp_path / "sample.txt"
    txt_path.write_text(
        "\n\n".join(
            [
                "REPEATED HEADER",
                "Useful content about controls and governance.",
                "1",
                "REPEATED HEADER",
                "More useful content about finance transformation.",
                "2",
                "REPEATED HEADER",
                "Closing content about digital skills.",
            ]
        ),
        encoding="utf-8",
    )

    documents = load_documents(tmp_path)
    txt_docs = [doc for doc in documents if doc.metadata["file_type"] == "txt"]

    assert len(txt_docs) == 3
    assert all(doc.text != "REPEATED HEADER" for doc in txt_docs)
    assert all(doc.text not in {"1", "2"} for doc in txt_docs)
