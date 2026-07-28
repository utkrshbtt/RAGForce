from __future__ import annotations

from enum import Enum


class Intent(str, Enum):
    QUESTION = "question"
    SUMMARY = "summary"
    PAGE = "page"
    METADATA = "metadata"


SUMMARY_KEYWORDS = (
    "summarize",
    "summary",
    "summarise",
    "tl;dr",
)

METADATA_KEYWORDS = (
    "how many pdf",
    "how many documents",
    "list pdf",
    "list documents",
    "uploaded files",
    "available documents",
)

PAGE_KEYWORDS = (
    "page ",
    "page:",
    "pg ",
)


def detect_intent(question: str) -> Intent:

    q = question.lower()

    if any(word in q for word in SUMMARY_KEYWORDS):
        return Intent.SUMMARY

    if any(word in q for word in METADATA_KEYWORDS):
        return Intent.METADATA

    if any(keyword in q for keyword in PAGE_KEYWORDS):
     return Intent.PAGE

    return Intent.QUESTION