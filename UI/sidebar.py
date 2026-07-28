import streamlit as st
from UI.components import reset_chat
from src.config import (
    VERSION,
    OLLAMA_EMBED_MODEL,
    GROQ_MODEL,
    TOP_K_RESULTS,
    ARCHITECTURE_STEPS,
)
def render_sidebar() -> None:
    """Build the full sidebar: branding, model info, controls, stats, arch."""
    with st.sidebar:
        # ── Branding ──
        st.markdown(
            '<p style="font-size:1.6rem;font-weight:700;'
            "background:linear-gradient(135deg,#7c6aef,#c084fc);"
            "-webkit-background-clip:text;-webkit-text-fill-color:transparent;"
            'letter-spacing:-0.02em;">🧠RAGForge</p>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<span class="info-badge">v{VERSION}</span>',
            unsafe_allow_html=True,
        )
        st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

        # ── Model information ──
        st.markdown("##### ⚙️ Model Stack")
        _stat_card("Embedding Model", OLLAMA_EMBED_MODEL)
        _stat_card("Vector Database", "FAISS")
        _stat_card("LLM Provider", "Groq")
        _stat_card("LLM Model", GROQ_MODEL)
        st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

        # ── Controls ──
        st.markdown("##### 🎛️ Controls")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑️ Clear Chat", use_container_width=True):
                reset_chat()
                st.rerun()
        with col2:
            label = "🔍 Sources: ON" if st.session_state.show_sources else "🔍 Sources: OFF"
            if st.button(label, use_container_width=True):
                st.session_state.show_sources = not st.session_state.show_sources
                st.rerun()

        st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

        # ── Session statistics ──
        st.markdown("##### 📊 Session Statistics")
        _stat_card("Questions Asked", str(st.session_state.total_queries))
        avg = (
            f"{st.session_state.total_time / st.session_state.total_queries:.2f}s"
            if st.session_state.total_queries
            else "—"
        )
        _stat_card("Avg. Response Time", avg)
        _stat_card("Top-K Results", str(TOP_K_RESULTS))
        st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

        # ── Architecture ──
        st.markdown("##### 🏗️ Architecture")
        _render_architecture()
        st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

        # ── About ──
        st.markdown("##### ℹ️ About This Project")
        st.markdown(
            "<p style='font-size:0.82rem;color:var(--text-secondary);line-height:1.6'>"
            "A Retrieval-Augmented Generation assistant that answers questions "
            "from your PDF documents using semantic search and an LLM. "
            "Documents are chunked, embedded with <b>nomic-embed-text</b>, "
            "stored in a <b>FAISS</b> index, and queried through a "
            "<b>LangChain RetrievalQA</b> chain powered by <b>Groq</b>.</p>",
            unsafe_allow_html=True,
        )


def _stat_card(label: str, value: str) -> None:
    """Render a single stat card in the sidebar."""
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">{label}</div>
            <div class="stat-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_architecture() -> None:
    """Render the RAG pipeline architecture diagram."""

    html_parts: list[str] = []

    for i, (icon, text) in enumerate(ARCHITECTURE_STEPS):

        html_parts.append(
            f"""
            <div class="arch-step">
                <span class="arch-icon">{icon}</span>
                <span class="arch-text">{text}</span>
            </div>
            """
        )

        if i < len(ARCHITECTURE_STEPS) - 1:
            html_parts.append(
                '<div class="arch-arrow">▼</div>'
            )

    st.markdown(
        "".join(html_parts),
        unsafe_allow_html=True,
    )