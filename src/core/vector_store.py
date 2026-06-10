"""
Vector store utilities - ChromaDB with persistence
"""

import os
import logging
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.core.config import settings

logger = logging.getLogger(__name__)

_embeddings_instance = None


def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    """Get cached embeddings instance."""
    global _embeddings_instance
    if _embeddings_instance is None:
        _embeddings_instance = GoogleGenerativeAIEmbeddings(
            model=settings.embedding_model,
            google_api_key=settings.google_api_key,
        )
        logger.info(f"Embeddings initialized: {settings.embedding_model}")
    return _embeddings_instance


def get_text_splitter() -> RecursiveCharacterTextSplitter:
    """Get text splitter with configured chunk size."""
    return RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", "।", ".", " "],
    )


def create_vector_store(text: str, persist_key: str = "") -> Chroma:
    """
    Create or load a persistent Chroma vector store.
    
    Args:
        text: Document text to embed
        persist_key: Unique key for persistence (e.g. 'ncert_class6_history_ch1')
                     If empty, creates in-memory store (no persistence)
    
    Returns:
        Chroma vector store
    """
    embeddings = get_embeddings()
    
    # Persistent store
    if persist_key:
        safe_key = "".join(c if c.isalnum() or c in "-_" else "_" for c in persist_key)
        persist_dir = os.path.join(settings.chroma_persist_dir, safe_key)
        
        if os.path.exists(persist_dir):
            logger.info(f"Loading existing vector store: {persist_dir}")
            try:
                return Chroma(
                    persist_directory=persist_dir,
                    embedding_function=embeddings,
                )
            except Exception as e:
                logger.warning(f"Could not load existing store, recreating: {e}")
        
        logger.info(f"Creating new vector store: {persist_dir}")
        os.makedirs(persist_dir, exist_ok=True)
        docs = get_text_splitter().create_documents([text])
        db = Chroma.from_documents(
            docs,
            embeddings,
            persist_directory=persist_dir,
        )
        logger.info(f"Vector store created: {len(docs)} chunks -> {persist_dir}")
        return db
    
    # In-memory store (no persistence)
    logger.info("Creating in-memory vector store")
    docs = get_text_splitter().create_documents([text])
    return Chroma.from_documents(docs, embeddings)


def similarity_search(db: Chroma, query: str, k: int = 5) -> str:
    """
    Run similarity search and return joined context string.
    
    Args:
        db: Chroma vector store
        query: Search query
        k: Number of results
    
    Returns:
        Joined context string from top-k results
    """
    try:
        results = db.similarity_search(query.strip(), k=k)
        if not results:
            return ""
        return "\n\n".join([r.page_content for r in results])
    except Exception as e:
        logger.error(f"Similarity search failed: {e}")
        return ""


def make_persist_key(*parts: str) -> str:
    """
    Helper to create clean persist keys.
    
    Usage:
        make_persist_key("ncert", "class6", "history", "chapter1")
        -> "ncert_class6_history_chapter1"
    """
    return "_".join(
        part.strip().lower().replace(" ", "_").replace("/", "_")
        for part in parts
        if part and part.strip()
    )
