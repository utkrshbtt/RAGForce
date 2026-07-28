from __future__ import annotations
from typing import Any
from langchain.chains import RetrievalQA
import streamlit as st

from src.chatbot import build_chain

defaults: dict[str, Any] = {
        "messages": [],           # list[dict] — chat history
        "show_sources": True,     # bool       — toggle source display
        "total_queries": 0,       # int        — stat counter
        "total_time": 0.0, 
        "uploaded_files": [],      
    }
def init_session_state() -> None:
   
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_chat() -> None:
    """
    Reset the current chat session.
    """

    st.session_state.messages = []
    st.session_state.total_queries = 0
    st.session_state.total_time = 0.0

@st.cache_resource(show_spinner="Loading RAG pipeline...")
def load_chain() -> RetrievalQA:
    
    return build_chain()