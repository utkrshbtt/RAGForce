from UI.document_manager import render_document_manager
from UI.result import DocumentManagerResult


def render_upload_panel() -> DocumentManagerResult:
    """
    Render the upload panel.
    """

    return render_document_manager()