from __future__ import annotations

import streamlit as st

from src.document_service import (
    DocumentInfo,
    document_service,
)


def render_document_card(
    document: DocumentInfo,
) -> bool:
    """
    Render a document card.

    Returns
    -------
    bool
        True if the document was deleted.
    """

    deleted = False

    with st.container(border=True):

        st.markdown(
            f"### 📘 {document.name}"
        )

        col1, col2 = st.columns(2)

        with col1:
            st.caption(
                f"📦 {document.size_mb:.2f} MB"
            )

        with col2:

            status = (
                "🟢 Indexed"
                if document.indexed
                else "🟡 Uploaded"
            )

            st.caption(status)

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "🗑 Delete",
                key=f"delete_{document.name}",
                use_container_width=True,
            ):

                with st.spinner(
                    "Deleting document..."
                ):

                    deleted = document_service.delete_document(
                        document.name
                    )

                if not deleted:

                    

                    st.error(
                        "Failed to delete document."
                    )

        with col2:

            st.button(
                "📄 Details",
                key=f"details_{document.name}",
                disabled=True,
                use_container_width=True,
            )

    return deleted       