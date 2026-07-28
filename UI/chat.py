from __future__ import annotations

import time
from typing import Any
import streamlit as st
from langchain_core.documents import Document
from src.query_processor import (is_summary_query,)

def render_chat_history() -> None:
    """Replay the full conversation from session state."""
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            # Re-render metadata for assistant messages
            if msg["role"] == "assistant":
                _render_response_time(msg.get("elapsed", 0.0))
                if st.session_state.show_sources and msg.get("sources"):
                    _render_sources(msg["sources"])


def handle_user_input(chain: Any) -> None:
    """Process new user input: call the chain, render results, update state."""
    question: str | None = st.chat_input(
        "Ask a question about your PDFs…",
    )
    if not question:
        return

    # ── Display user message ──
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    # ── Call the RAG chain ──
    with st.chat_message("assistant"):
        try:
            with st.spinner("🔮 Thinking…"):
                t0 = time.perf_counter()
                processed_query = question
                print(f"Processed Query: {processed_query}")
                summary_mode = is_summary_query(question)
                result: dict[str, Any] = chain.invoke({"query":  processed_query,
                 "summary_mode": summary_mode,})
                print("\n" + "=" * 80)
                print("QUESTION:", question)
                print("=" * 80)

                for i, doc in enumerate(result["source_documents"], 1):
                   print(f"\nDocument {i}")
                   print("File :", doc.metadata.get("source_file"))
                   print("Page :", doc.metadata.get("page"))
                   print(doc.page_content[:300])
              
                elapsed = time.perf_counter() - t0

            answer: str = result.get("result", "No answer returned.")
            sources: list[Document] = result.get("source_documents", [])

            # Render answer
            st.markdown(answer)
            _render_response_time(elapsed)

            # Conditionally render sources
            if st.session_state.show_sources and sources:
                _render_sources(sources)

            # Persist to session state
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer,
                    "elapsed": elapsed,
                    "sources": sources,
                }
            )
            st.session_state.total_queries += 1
            st.session_state.total_time += elapsed

        except Exception as exc:
            st.error(
                f"⚠️ **An error occurred while processing your question.**\n\n"
                f"`{type(exc).__name__}: {exc}`\n\n"
                f"Please check the backend logs or try again.",
                icon="🚨",
            )


# ════════════════════════════════════════════════════════════════════════════
#  SECTION 6 — Response metadata renderers
# ════════════════════════════════════════════════════════════════════════════

def _render_response_time(elapsed: float) -> None:
    """Display a small pill showing response latency."""
    if elapsed > 0:
        st.markdown(
            f'<div class="response-time">⏱️ {elapsed:.2f}s</div>',
            unsafe_allow_html=True,
        )


def _render_sources(sources: list[Document]) -> None:
    """Render source documents inside a collapsible expander."""
    with st.expander(f"📚 Sources ({len(sources)} documents)", expanded=False):
        for idx, doc in enumerate(sources, start=1):
            meta = doc.metadata or {}
            file_name: str = meta.get("source_file", "Unknown file")
            page_num: int = meta.get("page", 0) + 1  # 0-indexed → 1-indexed
            snippet: str = doc.page_content[:300].strip()
            if len(doc.page_content) > 300:
                snippet += "…"

            st.markdown(
                f"""
                <div class="source-card">
                    <div class="source-header">
                        <span class="source-file">📄 {file_name}</span>
                        <span class="source-page">Page {page_num}</span>
                    </div>
                    <div class="source-snippet">{snippet}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )