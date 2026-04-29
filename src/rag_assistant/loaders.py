from __future__ import annotations

import logging
import math
import re
from collections import Counter
from pathlib import Path

import fitz
from docx import Document as DocxDocument

from rag_assistant.config import SUPPORTED_EXTENSIONS
from rag_assistant.models import LoadedDocument

_MULTISPACE_RE = re.compile(r"[ \t]+")
_MULTIBLANK_RE = re.compile(r"\n{3,}")
_PAGE_NUMBER_RE = re.compile(r"^(page\s+)?\d+$", re.IGNORECASE)
_TXT_PIPE_RE = re.compile(r"\s*\|\s*")


def _clean_line(line: str) -> str:
    line = line.replace("\x00", " ").replace("\r", "").replace("\f", " ")
    line = _MULTISPACE_RE.sub(" ", line).strip()
    return line


def _normalize_text(text: str) -> str:
    text = text.replace("\x00", " ").replace("\r", "").replace("\f", "\n")
    text = _MULTISPACE_RE.sub(" ", text)
    text = _MULTIBLANK_RE.sub("\n\n", text)
    return text.strip()


def _repeated_margin_lines(pages: list[list[str]]) -> tuple[set[str], set[str]]:
    first_lines = Counter(lines[0] for lines in pages if lines)
    last_lines = Counter(lines[-1] for lines in pages if lines)
    threshold = max(3, math.ceil(len(pages) * 0.25)) if pages else 3

    repeated_first = {
        line
        for line, count in first_lines.items()
        if count >= threshold and len(line) <= 120
    }
    repeated_last = {
        line
        for line, count in last_lines.items()
        if count >= threshold and len(line) <= 120
    }
    return repeated_first, repeated_last


def _strip_pdf_margin_lines(
    lines: list[str],
    repeated_first: set[str],
    repeated_last: set[str],
) -> list[str]:
    cleaned = [line for line in lines if not _PAGE_NUMBER_RE.fullmatch(line.lower())]
    if cleaned and cleaned[0] in repeated_first:
        cleaned = cleaned[1:]
    if cleaned and cleaned[-1] in repeated_last:
        cleaned = cleaned[:-1]
    return cleaned


def _pdf_documents(file_path: Path) -> list[LoadedDocument]:
    documents: list[LoadedDocument] = []

    with fitz.open(file_path) as pdf:
        logging.info("Loading PDF: %s (%s pages)", file_path.name, pdf.page_count)
        raw_pages = []
        for page in pdf:
            # `sort=True` is noticeably slower on larger PDFs and was causing
            # local indexing to feel hung. Plain text extraction is much faster
            # and still adequate for this assignment corpus.
            lines = [_clean_line(line) for line in page.get_text("text").splitlines()]
            lines = [line for line in lines if line]
            raw_pages.append(lines)

        repeated_first, repeated_last = _repeated_margin_lines(raw_pages)

        for page_index, lines in enumerate(raw_pages, start=1):
            cleaned_lines = _strip_pdf_margin_lines(lines, repeated_first, repeated_last)
            text = _normalize_text("\n".join(cleaned_lines))
            if not text:
                continue

            documents.append(
                LoadedDocument(
                    text=text,
                    metadata={
                        "source": file_path.name,
                        "source_path": str(file_path),
                        "file_type": "pdf",
                        "page_number": page_index,
                        "section_number": 0,
                        "section_title": "",
                        "location_type": "page",
                        "location_value": page_index,
                    },
                )
            )

    return documents


def _docx_documents(file_path: Path) -> list[LoadedDocument]:
    logging.info("Loading DOCX: %s", file_path.name)
    doc = DocxDocument(file_path)
    documents: list[LoadedDocument] = []
    section_number = 0
    section_title = "Document"
    buffer: list[str] = []

    def flush() -> None:
        nonlocal buffer
        text = _normalize_text("\n\n".join(buffer))
        if not text:
            buffer = []
            return
        documents.append(
            LoadedDocument(
                text=text,
                metadata={
                    "source": file_path.name,
                    "source_path": str(file_path),
                    "file_type": "docx",
                    "page_number": 0,
                    "section_number": max(section_number, 1),
                    "section_title": section_title,
                    "location_type": "section",
                    "location_value": max(section_number, 1),
                },
            )
        )
        buffer = []

    for paragraph in doc.paragraphs:
        text = _normalize_text(paragraph.text)
        if not text:
            continue

        style_name = (paragraph.style.name or "").lower() if paragraph.style else ""
        is_heading = style_name.startswith("heading")
        if is_heading:
            flush()
            section_number += 1
            section_title = text
        else:
            if section_number == 0:
                section_number = 1
            buffer.append(text)

    flush()
    return documents


def _txt_documents(file_path: Path) -> list[LoadedDocument]:
    logging.info("Loading TXT: %s", file_path.name)
    content = file_path.read_text(encoding="utf-8", errors="ignore")
    raw_blocks = [
        _normalize_text(_TXT_PIPE_RE.sub(" ", block))
        for block in re.split(r"\n\s*\n+", content)
        if _normalize_text(_TXT_PIPE_RE.sub(" ", block))
    ]

    repeated_short_blocks = {
        block
        for block, count in Counter(raw_blocks).items()
        if count >= 3 and len(block) <= 120
    }

    blocks = [
        block
        for block in raw_blocks
        if block not in repeated_short_blocks
        and not _PAGE_NUMBER_RE.fullmatch(block.lower())
    ]

    documents: list[LoadedDocument] = []
    for index, block in enumerate(blocks, start=1):
        title = f"Section {index}"
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if lines and len(lines[0]) <= 120 and len(lines) > 1:
            title = lines[0]
        documents.append(
            LoadedDocument(
                text=block,
                metadata={
                    "source": file_path.name,
                    "source_path": str(file_path),
                    "file_type": "txt",
                    "page_number": 0,
                    "section_number": index,
                    "section_title": title,
                    "location_type": "section",
                    "location_value": index,
                },
            )
        )
    return documents


def load_documents(data_dir: Path) -> list[LoadedDocument]:
    if not data_dir.exists():
        raise FileNotFoundError(f"Input directory does not exist: {data_dir}")

    documents: list[LoadedDocument] = []
    for file_path in sorted(data_dir.iterdir()):
        if not file_path.is_file():
            continue
        suffix = file_path.suffix.lower()
        if suffix not in SUPPORTED_EXTENSIONS:
            continue

        if suffix == ".pdf":
            documents.extend(_pdf_documents(file_path))
        elif suffix == ".docx":
            documents.extend(_docx_documents(file_path))
        elif suffix == ".txt":
            documents.extend(_txt_documents(file_path))

    return documents
