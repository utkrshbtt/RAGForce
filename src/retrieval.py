from __future__ import annotations

from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings
from langchain_core.vectorstores import VectorStoreRetriever

from src.config import (
    VECTORSTORE_DIR,
    OLLAMA_EMBED_MODEL,
    TOP_K_RESULTS,
    SEARCH_TYPE,
)


def load_vectorstore() -> FAISS:
    

    if not VECTORSTORE_DIR.exists():

        raise FileNotFoundError(
            f"Vectorstore not found at "
            f"'{VECTORSTORE_DIR}'.\n"
            "Run ingestion first."
        )

    embeddings = OllamaEmbeddings(
        model=OLLAMA_EMBED_MODEL
    )

    vectorstore = FAISS.load_local(
        str(VECTORSTORE_DIR),
        embeddings,
        allow_dangerous_deserialization=True,
    )

    return vectorstore


def build_retriever(
    vectorstore: FAISS
) -> VectorStoreRetriever:
    
    if SEARCH_TYPE == "mmr":

        search_kwargs = {
            "k": TOP_K_RESULTS,
            "fetch_k": 60,
        }

    else:

        search_kwargs = {
            "k": TOP_K_RESULTS,
        }

    retriever = vectorstore.as_retriever(
        search_type=SEARCH_TYPE,
        search_kwargs=search_kwargs,
    )

    return retriever


def get_retriever() -> VectorStoreRetriever:
    

    vectorstore = load_vectorstore()

    return build_retriever(
        vectorstore
    )