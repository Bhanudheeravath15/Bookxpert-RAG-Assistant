from __future__ import annotations

from rag_assistant.pipeline import _replace_context_ids, build_citation


def test_build_citation_formats_pages_and_sections() -> None:
    page_citation = build_citation(
        {
            "source": "nist_ai_rmf_1_0.pdf",
            "location_type": "page",
            "page_number": 17,
        }
    )
    section_citation = build_citation(
        {
            "source": "ifac_digital_transformation_finance_professionals.txt",
            "location_type": "section",
            "section_number": 3,
            "section_title": "Digital Skills",
        }
    )

    assert page_citation == "[Source: nist_ai_rmf_1_0.pdf, Page 17]"
    assert section_citation == (
        "[Source: ifac_digital_transformation_finance_professionals.txt, "
        "Section 3 - Digital Skills]"
    )


def test_replace_context_ids_maps_internal_labels_to_final_citations() -> None:
    answer = "Finance teams need stronger review controls [C1] and role clarity [C2]."
    mapped = _replace_context_ids(
        answer,
        {
            "C1": "[Source: imf_genai_finance_risks.pdf, Page 9]",
            "C2": "[Source: ifac_digital_transformation_finance_professionals.txt, Section 2]",
        },
    )

    assert "[C1]" not in mapped
    assert "imf_genai_finance_risks.pdf" in mapped
    assert "ifac_digital_transformation_finance_professionals.txt" in mapped

