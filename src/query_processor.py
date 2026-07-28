from __future__ import annotations

from src.document_service import document_service

SUMMARY_KEYWORDS = (
    "summary",
    "summarize",
    "summarise",
)


def is_summary_query(question: str) -> bool:
    """
    Detect whether the user is asking
    for a document summary.
    """

    question = question.lower()

    return any(
        keyword in question
        for keyword in SUMMARY_KEYWORDS
    )


def detect_document(question: str) -> str | None:
    """
    Detect whether the user referenced
    one of the uploaded PDFs.
    """

    question = question.lower()

    for document in document_service.get_documents():

        stem = (
            document.name
            .lower()
            .replace(".pdf", "")
        )

        if stem in question:

            return document.name

    return None