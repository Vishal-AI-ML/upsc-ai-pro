"""
Lecture Agent - YouTube transcript, translation, notes, RAG chat
"""

import re
import logging
import requests
from dataclasses import dataclass

from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.core.llm import get_llm
from src.core.vector_store import create_vector_store, similarity_search, make_persist_key
from src.agents.lecture.prompts import (
    TRANSLATE_PROMPT, TOPIC_PROMPT, NOTES_PROMPT, CHAT_PROMPT
)

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────
# RESULT DATACLASS
# ─────────────────────────────────────────

@dataclass
class LectureResult:
    notes: str
    english_text: str
    topic_info: dict
    mindmap_html: str
    questions_html: str


# ─────────────────────────────────────────
# VIDEO ID EXTRACTION
# ─────────────────────────────────────────

def extract_video_id(url: str) -> str | None:
    """Extract YouTube video ID from URL."""
    if not url or not url.strip():
        return None
    patterns = [
        r"(?:v=)([0-9A-Za-z_-]{11})",
        r"(?:youtu.be/)([0-9A-Za-z_-]{11})",
        r"(?:embed/)([0-9A-Za-z_-]{11})",
        r"(?:shorts/)([0-9A-Za-z_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


# ─────────────────────────────────────────
# TRANSCRIPT FETCHING
# ─────────────────────────────────────────

def _fetch_json3(url: str) -> str:
    """Fetch and parse json3 subtitle format."""
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    data = r.json()
    text = " ".join([
        seg.get("utf8", "")
        for event in data.get("events", [])
        if event.get("segs")
        for seg in event["segs"]
    ]).strip()
    return text


def get_transcript(video_id: str) -> tuple[str, str]:
    """Get transcript using yt-dlp."""
    if not video_id:
        raise ValueError("Invalid YouTube URL — could not extract video ID.")
    
    try:
        import yt_dlp
    except ImportError:
        raise ValueError("yt-dlp not installed. Run: pip install yt-dlp")
    
    url = f"https://www.youtube.com/watch?v={video_id}"
    
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except Exception as e:
        logger.error(f"yt-dlp extract failed: {e}")
        raise ValueError(
            "Could not fetch video info.\n\n"
            "Possible reasons:\n"
            "• Video is private or age-restricted\n"
            "• Invalid URL\n\n"
            "Please check the URL and try again."
        )
    
    auto_captions = info.get("automatic_captions", {})
    manual_subs = info.get("subtitles", {})
    
    for source in [manual_subs, auto_captions]:
        for lang in ["hi", "hi-orig", "en"]:
            if lang not in source:
                continue
            for fmt in source[lang]:
                if fmt.get("ext") == "json3":
                    try:
                        text = _fetch_json3(fmt["url"])
                        if text.strip():
                            detected_lang = "hi" if "hi" in lang else "en"
                            logger.info(f"Transcript fetched: {len(text)} chars, lang={detected_lang}")
                            return text, detected_lang
                    except Exception as e:
                        logger.warning(f"json3 fetch failed lang={lang}: {e}")
                        continue
    
    raise ValueError(
        "Could not fetch transcript.\n\n"
        "Possible reasons:\n"
        "• Video has no subtitles/captions enabled\n"
        "• Video is private or age-restricted\n\n"
        "Try a different video."
    )


# ─────────────────────────────────────────
# TRANSLATION
# ─────────────────────────────────────────

def _translate_if_needed(text: str, lang: str) -> str:
    """Translate Hindi to English if needed."""
    hindi_ratio = sum(1 for c in text if '\u0900' <= c <= '\u097f') / max(len(text), 1)
    
    if lang == "en" and hindi_ratio < 0.15:
        logger.info("Already English — skipping translation")
        return text
    
    logger.info(f"Translating (Hindi ratio: {hindi_ratio:.1%})")
    
    splitter = RecursiveCharacterTextSplitter(chunk_size=5000, chunk_overlap=100)
    chunks = splitter.split_text(text)
    
    results = []
    chain = TRANSLATE_PROMPT | get_llm()
    for i, chunk in enumerate(chunks):
        logger.info(f"Translating chunk {i+1}/{len(chunks)}")
        try:
            results.append(chain.invoke({"text": chunk}).content)
        except Exception as e:
            logger.warning(f"Chunk {i+1} translation failed: {e}")
            results.append(chunk)
    
    return " ".join(results)


# ─────────────────────────────────────────
# TOPIC DETECTION
# ─────────────────────────────────────────

def _detect_topic(text: str) -> dict:
    """Detect lecture topic and UPSC relevance."""
    try:
        chain = TOPIC_PROMPT | get_llm()
        res = chain.invoke({"text": text[:2500]}).content
        result = {
            "topic": "Unknown",
            "paper": "Unknown",
            "syllabus": "Unknown",
            "subtopics": [],
        }
        for line in res.strip().split("\n"):
            if line.startswith("TOPIC:"):
                result["topic"] = line.replace("TOPIC:", "").strip()
            elif line.startswith("PAPER:"):
                result["paper"] = line.replace("PAPER:", "").strip()
            elif line.startswith("SYLLABUS:"):
                result["syllabus"] = line.replace("SYLLABUS:", "").strip()
            elif line.startswith("SUBTOPICS:"):
                result["subtopics"] = [s.strip() for s in line.replace("SUBTOPICS:", "").split(",")]
        return result
    except Exception as e:
        logger.error(f"Topic detection failed: {e}")
        return {"topic": "Unknown", "paper": "Unknown", "syllabus": "Unknown", "subtopics": []}


# ─────────────────────────────────────────
# MAIN PROCESSING
# ─────────────────────────────────────────

def process_lecture(youtube_url: str) -> dict:
    """Process YouTube lecture and generate notes."""
    video_id = extract_video_id(youtube_url)
    if not video_id:
        raise ValueError("Invalid YouTube URL")
    
    # Get transcript
    transcript, lang = get_transcript(video_id)
    
    # Translate if needed
    try:
        english_text = _translate_if_needed(transcript, lang)
    except Exception as e:
        logger.warning(f"Translation failed, using original: {e}")
        english_text = transcript
    
    # Detect topic
    topic_info = _detect_topic(english_text)
    logger.info(f"Topic: {topic_info['topic']} | Paper: {topic_info['paper']}")
    
    # Smart truncation for notes
    max_chars = 14000
    if len(english_text) > max_chars:
        mid_start = len(english_text) // 2 - 1000
        text_for_notes = (
            english_text[:8000] +
            "\n\n[...]\n\n" +
            english_text[mid_start:mid_start + 2000] +
            "\n\n[...]\n\n" +
            english_text[-2000:]
        )
    else:
        text_for_notes = english_text
    
    # Generate notes
    try:
        chain = NOTES_PROMPT | get_llm()
        notes = chain.invoke({
            "text": text_for_notes,
            "topic": topic_info["topic"],
            "paper": topic_info["paper"],
            "syllabus": topic_info["syllabus"],
        }).content
    except Exception as e:
        logger.error(f"Notes generation failed: {e}")
        notes = "⚠️ Notes generation failed. Please retry."
    
    # Create vector store for chat
    key = make_persist_key("lecture", video_id)
    create_vector_store(english_text, persist_key=key)
    
    return {
        "notes": notes,
        "mindmap_html": "",
        "questions_html": "",
        "topic_info": topic_info,
    }


# ─────────────────────────────────────────
# CHAT
# ─────────────────────────────────────────

def ask_lecture(
    question: str,
    video_id: str,
    topic_info: dict | None = None,
    chat_history: list | None = None,
):
    """Chat about lecture (streaming)."""
    if not question or not question.strip():
        yield "Please ask a specific question about the lecture."
        return
    
    # Load vector store
    import os
    from src.core.vector_store import get_embeddings
    from langchain_chroma import Chroma
    from src.core.config import settings
    
    key = make_persist_key("lecture", video_id)
    persist_dir = os.path.join(settings.chroma_persist_dir, key)
    
    if not os.path.exists(persist_dir):
        yield "Please process the lecture first before chatting."
        return
    
    db = Chroma(
        persist_directory=persist_dir,
        embedding_function=get_embeddings(),
    )
    
    ctx = similarity_search(db, question.strip(), k=5)
    if not ctx:
        yield "Could not find relevant content in this lecture. Try rephrasing."
        return
    
    topic = topic_info.get("topic", "Unknown") if topic_info else "Unknown"
    paper = topic_info.get("paper", "Unknown") if topic_info else "Unknown"
    
    try:
        chain = CHAT_PROMPT | get_llm()
        for chunk in chain.stream({
            "context": ctx,
            "question": question.strip(),
            "topic": topic,
            "paper": paper,
        }):
            if hasattr(chunk, "content"):
                yield chunk.content
    except Exception as e:
        logger.error(f"Lecture chat failed: {e}")
        yield "⚠️ Could not process your question. Please try again."
