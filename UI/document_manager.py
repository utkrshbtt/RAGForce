from __future__ import annotations

import streamlit as st

from src.document_service import document_service
from UI.document_card import render_document_card
from UI.result import DocumentManagerResult

# ==========================================================
# Upload Section
# ==========================================================

def render_upload_section():
    """
    Render the PDF upload widget.

    Returns
    -------
    list | None
        Uploaded PDF files.
    """

    with st.container(border=True):

        st.markdown("### ➕ Upload PDFs")

        uploaded_files = st.file_uploader(
            label="Choose one or more PDF files",
            type=["pdf"],
            accept_multiple_files=True,
        )

    return uploaded_files


# ==========================================================
# Document List
# ==========================================================

def render_documents_section() -> bool:

    deleted = False

    documents = document_service.get_documents()

    st.markdown("### 📚 Documents")

    if not documents:

        st.info(
    """
### 📂 No Documents

Upload one or more PDF files.

Once processed, they'll appear here.
"""
)

        return False

    for document in documents:

        if render_document_card(document):

            deleted = True

    return deleted


# ==========================================================
# Vector Database Section
# ==========================================================

def render_vector_database_section() -> bool:
    """
    Build or rebuild the vector database.

    Returns
    -------
    bool
        True if indexing succeeded.
    """

    processed = False

    documents = document_service.get_documents()

    with st.container(border=True):

        st.markdown("### 🚀 Vector Database")

        st.caption(
            "Generate embeddings and build the FAISS index."
        )

        if st.button(
            "🚀 Build Vector Database",
            use_container_width=True,
            type="primary",
        ):

            if not documents:

                st.warning(
                    "Please upload at least one PDF."
                )

                return False

            try:

                with st.spinner(
                    "📚 Building vector database..."
                ):

                    document_service.rebuild_vector_database()

                st.success(
                    "✅ Vector database built successfully."
                )

                processed = True

            except Exception as error:

                st.error(
                    f"❌ Failed to build vector database.\n\n{error}"
                )

    return processed


# ==========================================================
# Main Document Manager
# ==========================================================

def render_document_manager() -> DocumentManagerResult:
    """
    Render the complete document manager.
    """

    result = DocumentManagerResult()

    st.markdown("## 📂 Document Manager")

    st.caption(
        "Upload, manage and index PDF documents."
    )

    uploaded_files = render_upload_section()

    if uploaded_files:

      saved, skipped = document_service.save_documents(
        uploaded_files
    )

      if saved:

        st.toast(
            f"✅ {len(saved)} document(s) uploaded.",
            icon="📄",
        )

      if skipped:

        st.warning(
            f"⚠️ {len(skipped)} document(s) already exist and were skipped."
        )
        st.toast(
            "Documents saved.",
            icon="📄",
        )

    result.deleted = render_documents_section()

    if result.deleted:

     with st.spinner(
        "Updating vector database..."
    ):

        document_service.rebuild_vector_database()

     st.toast(
    "Knowledge base updated!",
    icon="✅",
)
    result.processed = render_vector_database_section()

    return result