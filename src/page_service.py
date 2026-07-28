from __future__ import annotations

import re

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.prompts import ChatPromptTemplate

from src.config import PDF_DIR


PAGE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are explaining a single page of a PDF.

Explain it clearly.

If it contains technical concepts,
simplify them.

Do not invent information.

Only use the provided page.
            """,
        ),
        (
            "human",
            """
Question:

{question}

Page:

{page}
            """,
        ),
    ]
)


def extract_page_number(question: str) -> int | None:
    match = re.search(
        r"\bpage\s+(\d+)\b",
        question.lower(),
    )

    if match:
        return int(match.group(1))

    return None


def load_page(
    document_name: str,
    page_number: int,
) -> str:

    pdf_path = PDF_DIR / document_name

    loader = PyPDFLoader(str(pdf_path))

    pages = loader.load()

    if page_number < 1 or page_number > len(pages):
        raise ValueError(
            f"Page {page_number} does not exist."
        )

    return pages[page_number - 1].page_content


def explain_page(
    document_name: str,
    page_number: int,
    question: str,
    llm,
) -> str:

    page = load_page(
        document_name,
        page_number,
    )

    messages = PAGE_PROMPT.format_messages(
        question=question,
        page=page,
    )

    response = llm.invoke(messages)

    return response.content