from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

PDF_DIR = BASE_DIR / "data"
VECTORSTORE_DIR = BASE_DIR / "vectorstore"   


APP_NAME = "PRE-EXAM FULL-NIGHTER"
VERSION = "1.0.0"

OLLAMA_EMBED_MODEL = "nomic-embed-text"
EMBED_BATCH_SIZE = 32

GROQ_API_KEY    = os.getenv("GROQ_API_KEY") 
GROQ_MODEL      = "llama-3.3-70b-versatile"

GROQ_TEMPERATURE = 0      
GROQ_MAX_TOKENS  = 1024    

CHUNK_SIZE = 1200
CHUNK_OVERLAP = 250

TOP_K_RESULTS = 20      
SEARCH_TYPE = "mmr"
LOG_LEVEL = "INFO"
SUMMARY_PAGES_PER_BATCH = 3

ARCHITECTURE_STEPS = [
    ("📄", "PDF Documents"),
    ("✂️", f"Text Chunking ({CHUNK_SIZE}/{CHUNK_OVERLAP})"),
    ("🔢", f"Embeddings ({OLLAMA_EMBED_MODEL})"),
    ("🗄️", f"FAISS Vector Store ({SEARCH_TYPE})"),
    ("🔍", f"Retriever (Top-{TOP_K_RESULTS})"),
    ("🤖", f"LLM ({GROQ_MODEL})"),
    ("💬", "Generated Answer"),
]