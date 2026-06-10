"""
LLM initialization - Async support, singleton pattern
"""

import logging
from functools import lru_cache
from langchain_google_genai import ChatGoogleGenerativeAI
from src.core.config import settings

logger = logging.getLogger(__name__)

_llm_instance = None
_fast_llm_instance = None


def get_llm() -> ChatGoogleGenerativeAI:
    """
    Main LLM - gemini-2.5-flash
    Use for: notes, CA, mentor, planner, evaluator, chat
    """
    global _llm_instance
    if _llm_instance is None:
        if not settings.google_api_key:
            raise ValueError("GOOGLE_API_KEY not set in .env file")
        _llm_instance = ChatGoogleGenerativeAI(
            model=settings.llm_model,
            google_api_key=settings.google_api_key,
            temperature=settings.llm_temperature,
            max_retries=settings.llm_max_retries,
        )
        logger.info(f"LLM initialized: {settings.llm_model}")
    return _llm_instance


def get_fast_llm() -> ChatGoogleGenerativeAI:
    """
    Fast LLM - gemini-2.5-flash-lite
    Use for: mindmap, questions, topic detection, translation
    """
    global _fast_llm_instance
    if _fast_llm_instance is None:
        if not settings.google_api_key:
            raise ValueError("GOOGLE_API_KEY not set in .env file")
        _fast_llm_instance = ChatGoogleGenerativeAI(
            model=settings.llm_fast_model,
            google_api_key=settings.google_api_key,
            temperature=0.2,
            max_retries=settings.llm_max_retries,
        )
        logger.info(f"Fast LLM initialized: {settings.llm_fast_model}")
    return _fast_llm_instance


def reset_llm() -> None:
    """Force re-initialize both LLMs."""
    global _llm_instance, _fast_llm_instance
    _llm_instance = None
    _fast_llm_instance = None
    logger.info("LLM instances reset")
