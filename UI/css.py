from pathlib import Path
import streamlit as st


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# assets/styles.css
CSS_FILE = BASE_DIR / "assets" / "styles.css"


def configure_page():
    st.set_page_config(
        page_title="RAGForge",
        page_icon="🧠",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def load_css() -> None:
    """Load custom CSS."""

    if not CSS_FILE.exists():
        st.error(f"CSS file not found:\n{CSS_FILE}")
        return

    css = CSS_FILE.read_text(encoding="utf-8")

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True,
    )