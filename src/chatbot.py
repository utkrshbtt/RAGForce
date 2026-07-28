from __future__ import annotations

from typing import Any

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from src.config import (
    GROQ_API_KEY,
    GROQ_MODEL,
    GROQ_MAX_TOKENS,
    GROQ_TEMPERATURE,
)

from src.intent import (
    Intent,
    detect_intent,
)

from src.query_processor import detect_document
from src.retrieval import get_retriever
from src.summarizer import summarize_document
from src.document_service import document_service
from src.page_service import (
    explain_page,
    extract_page_number,
)


PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are an AI assistant answering questions using uploaded PDF documents.

Rules:

- Answer ONLY using the retrieved context.
- Never invent information.
- If the answer is not present in the retrieved text, say:

"I could not find that information in the uploaded documents."

Context:

{context}
            """,
        ),
        (
            "human",
            "{question}",
        ),
    ]
)


class RAGChain:

    def __init__(self):

        self.retriever = get_retriever()

        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model=GROQ_MODEL,
            temperature=GROQ_TEMPERATURE,
            max_tokens=GROQ_MAX_TOKENS,
        )

    def invoke(
        self,
        inputs: dict[str, Any],
    ) -> dict[str, Any]:

        question = inputs["query"]

        intent = detect_intent(question)

        # =====================================================
        # SUMMARY ROUTE
        # =====================================================

        if intent == Intent.SUMMARY:

            document = detect_document(question)

            if document is None:
                return {
                    "result": (
                        "Please mention which document "
                        "you want to summarize."
                    ),
                    "source_documents": [],
                }

            summary = summarize_document(
                document,
                self.llm,
            )

            return {
                "result": summary,
                "source_documents": [],
            }

        # =====================================================
        # PAGE ROUTE
        # =====================================================

        elif intent == Intent.PAGE:

            document = detect_document(question)

            if document is None:
                return {
                    "result": (
                        "Please mention which document "
                        "you want to use."
                    ),
                    "source_documents": [],
                }

            page_number = extract_page_number(question)

            if page_number is None:
                return {
                    "result": "Please specify the page number.",
                    "source_documents": [],
                }

            try:

                explanation = explain_page(
                    document_name=document,
                    page_number=page_number,
                    question=question,
                    llm=self.llm,
                )

            except ValueError as e:

                return {
                    "result": str(e),
                    "source_documents": [],
                }

            return {
                "result": explanation,
                "source_documents": [],
            }

        # =====================================================
        # METADATA ROUTE
        # =====================================================

        elif intent == Intent.METADATA:

            documents = document_service.get_documents()

            if not documents:
                return {
                    "result": "No PDF documents are currently available.",
                    "source_documents": [],
                }

            result = (
                f"You currently have {len(documents)} PDF document(s):\n\n"
                + "\n".join(
                    f"• {doc.name}"
                    for doc in documents
                )
            )

            return {
                "result": result,
                "source_documents": [],
            }

        # =====================================================
        # QUESTION ANSWERING ROUTE
        # =====================================================

        else:

            docs = self.retriever.invoke(question)

            if not docs:
                return {
                    "result": (
                        "I could not find any relevant information "
                        "in the uploaded documents."
                    ),
                    "source_documents": [],
                }

            context = "\n\n".join(
                doc.page_content
                for doc in docs
            )

            messages = PROMPT.format_messages(
                question=question,
                context=context,
            )

            response = self.llm.invoke(messages)

            return {
                "result": response.content,
                "source_documents": docs,
            }


def build_chain():

    return RAGChain()