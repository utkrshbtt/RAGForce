from __future__ import annotations

from langchain_community.document_loaders import PyPDFLoader

from src.config import (
    PDF_DIR,
    SUMMARY_PAGES_PER_BATCH,
)
from langchain_core.prompts import ChatPromptTemplate

BATCH_SUMMARY_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are summarizing part of a larger document.

Write a concise summary of this section.

Focus on:
- Main ideas
- Important events
- Key concepts
- Important details

Do not mention that this is only part of a document.
Write naturally.
            """,
        ),
        (
            "human",
            "{context}",
        ),
    ]
)

def load_document_pages(
    document_name: str,
):
    """
    Load every page of the PDF.
    """

    pdf_path = PDF_DIR / document_name

    if not pdf_path.exists():
        raise FileNotFoundError(document_name)

    loader = PyPDFLoader(str(pdf_path))

    return loader.load()


def build_batches(
    pages,
):
    """
    Group pages into batches.
    """

    batches = []

    for i in range(
        0,
        len(pages),
        SUMMARY_PAGES_PER_BATCH,
    ):

        batches.append(
            pages[i : i + SUMMARY_PAGES_PER_BATCH]
        )

    return batches

def summarize_batch(
    batch,
    llm,
):
    

    context = "\n\n".join(
        page.page_content
        for page in batch
    )

    messages = BATCH_SUMMARY_PROMPT.format_messages(
        context=context,
    )

    response = llm.invoke(messages)

    return response.content

def map_summaries(
    batches,
    llm,
):
    """
    Summarize every batch.
    """

    summaries = []

    total = len(batches)

    for index, batch in enumerate(batches, start=1):

        print(f"Summarizing batch {index}/{total}")

        summary = summarize_batch(
            batch,
            llm,
        )

        summaries.append(summary)

    return summaries

FINAL_SUMMARY_PROMPT = ChatPromptTemplate.from_messages(
[
(
"system",
"""
You are given summaries of different sections
of the same document.

Combine them into one coherent summary.

Structure your response as:

# Overview

# Main Themes

# Important Characters

# Key Ideas

# Important Takeaways

Avoid repetition.

Write naturally.

Do not mention individual batches.
"""
),
(
"human",
"{summaries}",
),
]
)
def combine_summaries(
    summaries,
    llm,
):

    combined = "\n\n".join(summaries)

    messages = FINAL_SUMMARY_PROMPT.format_messages(
        summaries=combined,
    )

    response = llm.invoke(messages)

    return response.content

def summarize_document(
    document_name,
    llm,
):
    pages = load_document_pages(document_name)

    batches = build_batches(pages)

    summaries = map_summaries(
    batches,
    llm,
)
    final_summary = combine_summaries(
        summaries,
        llm,
    )
    return combine_summaries(
    summaries,
    llm,
)