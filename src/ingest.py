from __future__ import annotations

import logging
import time
from pathlib import Path

from tqdm import tqdm

from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings

from src.config import (
    PDF_DIR,
    VECTORSTORE_DIR,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    OLLAMA_EMBED_MODEL,
    EMBED_BATCH_SIZE,
)

from src.utils import clean_text

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


# ==========================================================
# Load PDFs
# ==========================================================

def load_pdfs() -> list[Document]:
    """
    Load every PDF from the data directory.
    """

    pdf_paths = sorted(PDF_DIR.glob("*.pdf"))

    if not pdf_paths:
        raise FileNotFoundError(
            f"No PDF files found in '{PDF_DIR}'."
        )

    documents: list[Document] = []

    logger.info(
        "Loading %d PDF(s)...",
        len(pdf_paths),
    )

    for pdf in tqdm(pdf_paths, desc="Loading PDFs"):

        try:

            loader = PyPDFLoader(str(pdf))

            pages = loader.load()

            pages = loader.load()

            logger.info(
    "📄 %s -> %d pages loaded", pdf.name,len(pages),)

            for page in pages:
              page.metadata["source_file"] = pdf.name

            documents.extend(pages)

            logger.info(
    "📚 Total pages accumulated: %d",
    len(documents),
)          

        except Exception as error:

            logger.error(
                "Failed to load %s : %s",
                pdf.name,
                error,
            )

    logger.info(
        "Loaded %d pages.",
        len(documents),
    )

    return documents


# ==========================================================
# Split Documents
# ==========================================================

def split_documents(
    documents: list[Document],
) -> list[Document]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )

    chunks = splitter.split_documents(documents)

    for chunk in chunks:

        chunk.page_content = clean_text(
            chunk.page_content
        )

        chunk.metadata["chunk_size"] = CHUNK_SIZE

        chunk.metadata["embedding_model"] = (
            OLLAMA_EMBED_MODEL
        )
    logger.info("=" * 60)
    logger.info("Chunk Statistics")
    logger.info("Pages received : %d", len(documents))
    logger.info("Chunks created : %d", len(chunks))
    logger.info("Chunk size     : %d", CHUNK_SIZE)
    logger.info("Chunk overlap  : %d", CHUNK_OVERLAP)
    logger.info("=" * 60)
    logger.info(
        "Created %d chunks.",
        len(chunks),
    )

    return chunks


# ==========================================================
# Build Vector Store
# ==========================================================

def build_vectorstore(
    chunks: list[Document],
) -> FAISS:

    embeddings = OllamaEmbeddings(
        model=OLLAMA_EMBED_MODEL,
    )

    texts = [
        chunk.page_content
        for chunk in chunks
    ]

    metadatas = [
        chunk.metadata
        for chunk in chunks
    ]

    logger.info(
        "Embedding %d chunks...",
        len(texts),
    )

    start = time.time()

    vectors = []

    for i in tqdm(
        range(
            0,
            len(texts),
            EMBED_BATCH_SIZE,
        ),
        desc="Embedding",
    ):
    
        batch = texts[
            i:i + EMBED_BATCH_SIZE
        ]

        vectors.extend(
            embeddings.embed_documents(batch)
        )
        logger.info(
    "Generated %d embeddings.",
    len(vectors),)

    vectorstore = FAISS.from_embeddings(
        text_embeddings=list(
            zip(texts, vectors)
        ),
        embedding=embeddings,
        metadatas=metadatas,
    )

    logger.info(
        "Embedding completed in %.2f seconds.",
        time.time() - start,
    )

    return vectorstore


# ==========================================================
# Save Vector Store
# ==========================================================

def save_vectorstore(
    vectorstore: FAISS,
) -> None:

    VECTORSTORE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    vectorstore.save_local(
        str(VECTORSTORE_DIR)
    )

    logger.info(
    "Vector store saved."
)

    logger.info(
    "FAISS contains %d vectors.",
    vectorstore.index.ntotal,
)


# ==========================================================
# Main Pipeline
# ==========================================================

def ingest_documents() -> None:
    """
    Build a fresh FAISS vector database
    from every PDF in the data directory.
    """

    logger.info(
        "=" * 60
    )

    logger.info(
        "Starting ingestion pipeline..."
    )

    documents = load_pdfs()

    chunks = split_documents(
        documents
    )

    vectorstore = build_vectorstore(
        chunks
    )

    save_vectorstore(
        vectorstore
    )

    logger.info(
        "Ingestion completed successfully."
    )

    logger.info(
        "=" * 60
    )


def main() -> None:

    ingest_documents()


if __name__ == "__main__":
    main()