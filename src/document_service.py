from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.config import PDF_DIR
from src.ingest import ingest_documents


@dataclass
class DocumentInfo:
    """
    Represents one stored document.
    """

    path: Path
    name: str
    size_mb: float
    indexed: bool = True


class DocumentService:

    def __init__(self):

        PDF_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

    # ---------------------------------------------------------

    def get_documents(self) -> list[DocumentInfo]:

        documents = []

        for pdf in sorted(PDF_DIR.glob("*.pdf")):

            documents.append(
                DocumentInfo(
                    path=pdf,
                    name=pdf.name,
                    size_mb=pdf.stat().st_size / (1024 * 1024),
                    indexed=True,
                )
            )

        return documents

    # ---------------------------------------------------------
    def save_documents(
    self,
    uploaded_files,
) -> tuple[list[str], list[str]]:
     """
    Save uploaded PDFs.

    Returns
    -------
    tuple[list[str], list[str]]
        (saved_files, skipped_files)
    """

     saved_files = []
     skipped_files = []

     for pdf in uploaded_files:

        destination = PDF_DIR / pdf.name

        if destination.exists():

            skipped_files.append(pdf.name)
            continue

        with destination.open("wb") as f:
            f.write(pdf.getbuffer())

        saved_files.append(pdf.name)

     return saved_files, skipped_files
    

    def rebuild_vector_database(self):

        ingest_documents()

    # ---------------------------------------------------------

    def delete_document(
    self,
    document_name: str,
) -> bool:
      """
    Delete a PDF document.

    Returns
    -------
    bool
        True if deletion succeeded.
     """

      path = PDF_DIR / document_name

      if not path.exists():
        return False

      path.unlink()
 
      return True

    # ---------------------------------------------------------

    def clear_documents(self):

        for pdf in PDF_DIR.glob("*.pdf"):

            pdf.unlink()


document_service = DocumentService()
def count_documents(self) -> int:
    """
    Return the total number of stored PDFs.
    """

    return len(self.get_documents())


def document_names(self) -> list[str]:
    """
    Return the names of all stored PDFs.
    """

    return [
        document.name
        for document in self.get_documents()
    ]