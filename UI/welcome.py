import streamlit as st
def render_hero() -> None:
    """Render the main page hero title."""
    st.markdown(
        '<div class="hero-title">RAGForge</div>'
        '<div class="hero-subtitle">'
        "Build your own knowledge base and chat with your documents using AI."
        "</div>",
        unsafe_allow_html=True,
    )


def render_welcome() -> None:
    """Show a welcome card when conversation is empty."""
    st.markdown(
        """
        <div class="welcome-card">
            <h3>👋 Welcome!</h3>
            <p>I can answer questions about your uploaded PDF documents.<br>
            Type a question below to get started.</p>
            <div class="welcome-suggestions">
                <div class="suggestion-chip">📖 Summarise chapter 1</div>
                <div class="suggestion-chip">🔍 What is gradient descent?</div>
                <div class="suggestion-chip">📊 Explain the key concepts</div>
                <div class="suggestion-chip">💡 Compare two approaches</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
