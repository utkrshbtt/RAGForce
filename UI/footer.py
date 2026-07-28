import streamlit as st
from src.config import VERSION
def render_footer() -> None:
    """Render an application footer."""
    st.markdown(
        """
        <div class="app-footer">
            Built with ❤️ using
            <b>LangChain</b> · <b>FAISS</b> · <b>Groq</b> · <b>Streamlit</b>
            <br>
            RAGForge v"""
        + VERSION
        + """
        </div>
        """,
        unsafe_allow_html=True,
    )
