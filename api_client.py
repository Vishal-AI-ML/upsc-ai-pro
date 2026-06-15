"""
api_client.py — HTTP shim for the UPSC AI Pro Streamlit frontend.

Drop-in replacements for the old in-process `app.agents.*` functions.
Everything is routed through the FastAPI backend (src/api) over HTTP, using the
JWT token stored by auth_gate after login.

The public function names/signatures here intentionally mirror what app.py
already imports, so app.py only needs its import lines changed.
"""
import os
import re
import json
from types import SimpleNamespace
from urllib.parse import quote

import requests

# Reuse the same backend config + auth header as the login gate.
try:
    from auth_gate import BACKEND_URL, API_PREFIX, api_headers
except Exception:  # pragma: no cover - fallback if auth_gate changes
    BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
    API_PREFIX = os.getenv("API_PREFIX", "/api/v1")

    def api_headers():
        return {}

BASE = f"{BACKEND_URL}{API_PREFIX}"
TIMEOUT = 300  # LLM calls can be slow


# ─────────────────────────────────────────
# LOW-LEVEL HELPERS
# ─────────────────────────────────────────
def _url(path):
    return f"{BASE}{path}"


def _history(chat_history):
    """Normalize chat history into [{role, content}] or None."""
    if not chat_history:
        return None
    out = []
    for m in chat_history:
        if isinstance(m, dict):
            out.append({
                "role": m.get("role", "user"),
                "content": m.get("content", ""),
            })
    return out or None


def _err_text(r):
    if r.status_code == 401:
        return "⚠️ Session expired. Please log out and log in again."
    try:
        detail = r.json().get("detail")
    except Exception:
        detail = None
    return f"⚠️ Error {r.status_code}: {detail or r.text[:300]}"


def _stream_post(path, json_body=None, params=None):
    """POST to a streaming text/plain endpoint; yield text chunks.
    Safe to pass directly to st.write_stream(...)."""
    headers = dict(api_headers())
    try:
        with requests.post(
            _url(path), json=json_body, params=params,
            headers=headers, stream=True, timeout=TIMEOUT,
        ) as r:
            if r.status_code != 200:
                yield _err_text(r)
                return
            r.encoding = "utf-8"
            for chunk in r.iter_content(chunk_size=None, decode_unicode=True):
                if chunk:
                    yield chunk
    except requests.RequestException as e:
        yield f"⚠️ Backend connection error: {e}"


def _post_json(path, json_body=None, params=None):
    headers = dict(api_headers())
    r = requests.post(_url(path), json=json_body, params=params,
                      headers=headers, timeout=TIMEOUT)
    if not r.ok:
        try:
            detail = r.json().get("detail")
        except Exception:
            detail = None
        raise RuntimeError(detail or (str(r.status_code) + ": " + r.text[:300]))
    return r.json()


def _get_json(path, params=None):
    headers = dict(api_headers())
    r = requests.get(_url(path), params=params, headers=headers, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def send_feedback(rating, question="", answer="", agent="mentor", comment=""):
    """Fire-and-forget thumbs up/down. Returns True on success, never raises."""
    try:
        _post_json("/feedback/submit", json_body={
            "rating": rating,
            "agent": agent,
            "question": question,
            "answer": answer,
            "comment": comment,
        })
        return True
    except Exception:
        return False


# ─────────────────────────────────────────
# MENTOR
# ─────────────────────────────────────────
def mentor_reply(question, student_context=None, chat_history=None):
    body = {"question": question, "chat_history": _history(chat_history)}
    if student_context:
        body["student_context"] = student_context
    return _stream_post("/mentor/chat", json_body=body)


# ─────────────────────────────────────────
# PLANNER
# ─────────────────────────────────────────
def generate_plan(year, hrs, optional, weak, attempt):
    goal = str(year)
    if "UPSC" not in goal.upper():
        goal = f"UPSC {year}"
    body = {
        "goal": goal,
        "hours": str(hrs),
        "optional": optional or "Not decided",
        "weak": weak or "Not specified",
        "attempt_number": str(attempt),
    }
    return _stream_post("/planner/generate", json_body=body)


# ─────────────────────────────────────────
# LECTURE
# ─────────────────────────────────────────
_YT_RE = re.compile(r"(?:v=|/shorts/|youtu\.be/|/embed/|/v/)([0-9A-Za-z_-]{11})")
_lecture_cache = {}


def extract_video_id(url):
    if not url:
        return ""
    m = _YT_RE.search(url)
    if m:
        return m.group(1)
    s = url.strip()
    if re.fullmatch(r"[0-9A-Za-z_-]{11}", s):
        return s
    return ""


def _process_lecture(video_id, medium="English"):
    data = _post_json(
        "/lecture/process",
        {"youtube_url": "https://www.youtube.com/watch?v=" + str(video_id), "medium": medium},
    )
    _lecture_cache[video_id] = data
    return data


def get_transcript(video_id, medium="English"):
    """Backend does transcript + notes in one /process call. We trigger it here
    and carry `video_id` forward as the 'transcript' token."""
    _process_lecture(video_id, medium)
    return video_id, "auto"


def generate_notes(transcript, lang=None):
    video_id = transcript  # carried from get_transcript
    data = _lecture_cache.get(video_id) or _process_lecture(video_id)
    return SimpleNamespace(
        notes=data.get("notes", ""),
        topic_info=data.get("topic_info", {}) or {},
        video_id=data.get("video_id", video_id),
        mindmap_html=data.get("mindmap_html", "") or "",
        questions_html=data.get("questions_html", "") or "",
        english_text="",  # vector store is built server-side; not needed here
    )


def create_vector_store_for_lecture(english_text, video_id=None):
    # No-op on the client; the backend persists the vector store. Return the
    # handle (video_id) used by ask_lecture.
    return video_id


def ask_lecture(question, db, topic_info=None, chat_history=None):
    body = {
        "question": question,
        "video_id": db,
        "topic_info": topic_info,
        "chat_history": _history(chat_history),
    }
    return _stream_post("/lecture/chat", json_body=body)


# ─────────────────────────────────────────
# EVALUATOR
# ─────────────────────────────────────────
def evaluate_answer(question, answer):
    return _stream_post("/evaluator/evaluate",
                        json_body={"question": question, "answer": answer})


def evaluate_mains(question, answer, marks=10, keywords=None, word_limit=150, **kwargs):
    body = {
        "question": question,
        "answer": answer,
        "marks": int(marks) if marks else 10,
        "keywords": keywords or None,
        "word_limit": int(word_limit) if word_limit else 150,
    }
    return _stream_post("/evaluator/mains", json_body=body)


def get_model_answer(question, marks=10, keywords=None, word_limit=150, **kwargs):
    body = {
        "question": question,
        "marks": int(marks) if marks else 10,
        "keywords": keywords or None,
        "word_limit": int(word_limit) if word_limit else 150,
    }
    return _stream_post("/evaluator/model-answer", json_body=body)


# ─────────────────────────────────────────
# NCERT
# ─────────────────────────────────────────
_ncert_cache = {}


def get_classes():
    try:
        return _get_json("/ncert/classes").get("items", [])
    except Exception:
        return []


def get_subjects(class_name):
    if not class_name:
        return []
    try:
        return _get_json(f"/ncert/subjects/{quote(str(class_name))}").get("items", [])
    except Exception:
        return []


def get_chapters(class_name, subject):
    if not class_name or not subject:
        return []
    try:
        path = f"/ncert/chapters/{quote(str(class_name))}/{quote(str(subject))}"
        return _get_json(path).get("items", [])
    except Exception:
        return []


def read_chapter_pdf(class_name, subject, chapter):
    """One /ncert/study call returns notes + mindmap + questions + chapter_path.
    We cache it so make_notes/make_db can reuse it. Returns (text, pdf_path).
    The pdf_path is server-side; frontend + backend run on the same machine."""
    data = _post_json("/ncert/study", {
        "class_name": class_name,
        "subject": subject,
        "chapter": chapter,
    })
    _ncert_cache["_last"] = data
    path = data.get("chapter_path", "")
    return "", path


def make_notes(text, class_name=None, subject=None):
    data = _ncert_cache.get("_last", {})
    return (
        data.get("notes", ""),
        data.get("mindmap_html", "") or "",
        data.get("questions_html", "") or "",
    )


def make_db(text, class_name=None, subject=None, chapter=None):
    return {"class_name": class_name, "subject": subject, "chapter": chapter}


def ask_ncert(question, db, class_name=None, subject=None, chat_history=None):
    db = db or {}
    body = {
        "question": question,
        "class_name": class_name or db.get("class_name", ""),
        "subject": subject or db.get("subject", ""),
        "chapter": db.get("chapter", ""),
        "chat_history": _history(chat_history),
    }
    return _stream_post("/ncert/chat", json_body=body)


# ─────────────────────────────────────────
# UPLOAD (PDF study tool)
# ─────────────────────────────────────────
_upload_cache = {}


def read_uploaded_pdf(uploaded_file):
    """Send the Streamlit UploadedFile to /upload/process (multipart).
    Returns (text, filename, pdf_hash)."""
    filename = getattr(uploaded_file, "name", "document.pdf")
    if hasattr(uploaded_file, "getvalue"):
        content = uploaded_file.getvalue()
    else:
        content = uploaded_file.read()
    files = {"file": (filename, content, "application/pdf")}
    headers = dict(api_headers())  # let requests set the multipart Content-Type
    r = requests.post(_url("/upload/process"), files=files,
                      headers=headers, timeout=TIMEOUT)
    if not r.ok:
        try:
            detail = r.json().get("detail")
        except Exception:
            detail = None
        raise RuntimeError(detail or (str(r.status_code) + ": " + r.text[:300]))
    data = r.json()
    h = data.get("hash", "")
    _upload_cache[h] = data
    _upload_cache["_last"] = data
    return "", filename, h


def make_upload_notes(text, filename=None):
    data = _upload_cache.get("_last", {})
    bi = data.get("book_info", {}) or {}
    notes = data.get("notes", "")
    book_name = bi.get("book") or bi.get("book_name") or filename or "Uploaded Document"
    paper = bi.get("paper", "Check Syllabus")
    subject_area = bi.get("subject", "General")
    return notes, book_name, paper, subject_area


def make_upload_db(text, file_hash=None):
    data = _upload_cache.get(file_hash) or _upload_cache.get("_last", {})
    return {"pdf_hash": file_hash, "book_info": data.get("book_info", {}) or {}}


def ask_upload(question, db, book_name=None, paper=None, chat_history=None):
    db = db or {}
    pdf_hash = db.get("pdf_hash", "")
    book_info = db.get("book_info", {}) or {}
    # The /upload/chat route takes pdf_hash as a query param and embeds both the
    # ChatRequest body and book_info, so the JSON body is keyed by param name.
    body = {
        "request": {"question": question, "chat_history": _history(chat_history)},
        "book_info": book_info,
    }
    return _stream_post("/upload/chat", json_body=body, params={"pdf_hash": pdf_hash})


# ─────────────────────────────────────────
# CURRENT AFFAIRS
# ─────────────────────────────────────────
def get_available_dates():
    try:
        return _get_json("/current-affairs/dates").get("dates", [])
    except Exception:
        return []


def get_daily_ca(date):
    return _stream_post("/current-affairs/daily", json_body={"date": date})


def get_editorial_topics():
    try:
        return _get_json("/current-affairs/topics").get("topics", [])
    except Exception:
        return []


def get_editorial(topic):
    return _stream_post("/current-affairs/editorial", json_body={"topic": topic})


def get_available_months():
    try:
        months = _get_json("/current-affairs/months").get("months", [])
        return [tuple(m) if isinstance(m, list) else m for m in months]
    except Exception:
        return []


def get_monthly_summary(month, year):
    return _stream_post("/current-affairs/monthly",
                        json_body={"month": str(month), "year": str(year)})


# ─────────────────────────────────────────
# PYQ
# ─────────────────────────────────────────
_GS_SUBJECTS = {
    "GS1": ["Any Subject", "History", "Geography", "Indian Society",
            "Art & Culture", "World History"],
    "GS2": ["Any Subject", "Polity", "Governance", "Constitution",
            "Social Justice", "International Relations"],
    "GS3": ["Any Subject", "Economy", "Environment", "Science & Tech",
            "Internal Security", "Disaster Management"],
    "GS4": ["Any Subject", "Ethics", "Integrity", "Aptitude", "Case Studies"],
}


def get_subjects_for_paper(paper):
    return _GS_SUBJECTS.get(paper, ["Any Subject", "General Studies"])


def _answer_to_idx(ans, opts):
    if ans is None:
        return 0
    s = str(ans).strip()
    m = re.match(r"^\(?([a-dA-D])\)?", s)
    if m:
        return ord(m.group(1).lower()) - 97
    for i, o in enumerate(opts or []):
        if str(o).strip().lower() == s.lower():
            return i
    if s.isdigit():
        return max(0, int(s) - 1)
    return 0


def _normalize_questions(qs, paper=None, subject=None):
    out = []
    for q in qs or []:
        if not isinstance(q, dict):
            continue
        opts = q.get("options") or []
        if isinstance(opts, str):
            opts = [
                re.sub(r"^\s*\(?[a-dA-D][\)\.]\s*", "", ln).strip()
                for ln in opts.splitlines()
                if ln.strip() and re.match(r"^\s*\(?[a-dA-D][\)\.]", ln)
            ]
        ans = q.get("answer", "")
        ans_idx = q.get("answer_idx")
        if ans_idx is None:
            ans_idx = _answer_to_idx(ans, opts)
        q2 = dict(q)
        if isinstance(opts, list) and len(opts) > 6:
            opts = opts[:4]
        q2["options"] = opts
        _qt = str(q.get("type", "")).strip().lower()
        if "main" in _qt or "descriptive" in _qt or "subjective" in _qt:
            q2["type"] = "mains"
        elif _qt in ("mcq", "mcqs", "prelims", "objective") or opts:
            q2["type"] = "prelims"
        else:
            q2["type"] = "mains"
        q2["answer_idx"] = ans_idx if isinstance(ans_idx, int) else 0
        if not (0 <= q2["answer_idx"] < len(opts)):
            q2["answer_idx"] = 0
        if opts and 0 <= q2["answer_idx"] < len(opts):
            q2["answer"] = opts[q2["answer_idx"]]
        elif isinstance(ans, str):
            q2["answer"] = ans
        q2.setdefault("paper", paper or q.get("paper", ""))
        q2.setdefault("subject", subject or q.get("subject", ""))
        q2.setdefault("explanation", q.get("explanation", ""))
        q2.setdefault("question", q.get("question", ""))
        out.append(q2)
    return out


def generate_ai_questions(paper=None, subject=None, q_type="Prelims",
                          marks=10, count=5, difficulty="Medium"):
    qt = str(q_type).lower()
    question_type = "mcq" if (qt.startswith("prelims") or qt == "mcq") else "mains"
    topic = subject if (subject and subject != "General Studies") else (paper or "General Studies")
    body = {
        "topic": topic,
        "question_type": question_type,
        "difficulty": str(difficulty).lower(),
        "num_questions": int(count),
        "marks": int(marks),
    }
    try:
        data = _post_json("/pyq/generate/sync", json_body=body)
        text = data.get("response", "")
        if not text.strip():
            return []
        parsed = _post_json("/pyq/parse", json_body={"text": text})
        return _normalize_questions(parsed.get("questions", []),
                                    paper=paper, subject=subject)
    except Exception:
        return []


def parse_pasted_question(text):
    try:
        data = _post_json("/pyq/parse", json_body={"text": text})
        qs = _normalize_questions(data.get("questions", []))
        return qs[0] if qs else {}
    except Exception:
        return {}


# ─────────────────────────────────────────
# PERSONAL PYQ BANK (grounded on the user's own uploaded papers)
# ─────────────────────────────────────────
def upload_pyq_bank(uploaded_file):
    """Upload a PYQ PDF into the user's personal grounded bank. Returns dict result."""
    filename = getattr(uploaded_file, "name", "questions.pdf")
    if hasattr(uploaded_file, "getvalue"):
        content = uploaded_file.getvalue()
    else:
        content = uploaded_file.read()
    files = {"file": (filename, content, "application/pdf")}
    headers = dict(api_headers())  # let requests set the multipart Content-Type
    r = requests.post(_url("/pyq/bank/upload"), files=files,
                      headers=headers, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def pyq_bank_status():
    """Return True if the user has uploaded at least one PYQ PDF."""
    try:
        return bool(_get_json("/pyq/bank/status").get("exists"))
    except Exception:
        return False


def generate_bank_questions(paper=None, subject=None, q_type="Prelims",
                            marks=10, count=5, difficulty="Medium"):
    """Generate questions grounded on the user's uploaded bank, normalized for the practice UI.

    Returns {"questions": [...], "notice": str}. `notice` is set when the bank is
    empty / doesn't cover the topic, so the UI can show a friendly message.
    """
    qt = str(q_type).lower()
    question_type = "mcq" if (qt.startswith("prelims") or qt == "mcq") else "mains"
    topic = subject if (subject and subject != "General Studies") else (paper or "")
    body = {
        "topic": topic or "",
        "question_type": question_type,
        "num_questions": int(count),
        "marks": int(marks),
        "difficulty": str(difficulty).lower(),
    }
    try:
        data = _post_json("/pyq/bank/generate/sync", json_body=body)
        text = data.get("response", "") or ""
        parsed = _post_json("/pyq/parse", json_body={"text": text})
        qs = _normalize_questions(parsed.get("questions", []),
                                  paper=paper, subject=subject)
        notice = ""
        if not qs:
            for ln in text.splitlines():
                if ln.strip():
                    notice = ln.strip().lstrip("> ").strip()
                    break
        return {"questions": qs, "notice": notice}
    except Exception:
        return {"questions": [], "notice": ""}


def clear_pyq_bank():
    """Delete the user's personal PYQ bank."""
    try:
        return _post_json("/pyq/bank/clear")
    except Exception:
        return {"cleared": False}


def generate_lecture_questions(youtube_url, paper=None, subject=None, q_type="Prelims",
                               marks=10, count=5, difficulty="Medium"):
    """Generate questions grounded on a processed YouTube lecture, normalized for the UI.

    Returns {"questions": [...], "notice": str}. `notice` is set when the lecture
    isn't processed yet / doesn't cover the topic, so the UI can show a message.
    """
    qt = str(q_type).lower()
    question_type = "mcq" if (qt.startswith("prelims") or qt == "mcq") else "mains"
    topic = subject if (subject and subject != "General Studies") else ""
    body = {
        "youtube_url": youtube_url,
        "topic": topic or "",
        "question_type": question_type,
        "num_questions": int(count),
        "marks": int(marks),
        "difficulty": str(difficulty).lower(),
    }
    try:
        data = _post_json("/pyq/lecture/generate/sync", json_body=body)
        text = data.get("response", "") or ""
        parsed = _post_json("/pyq/parse", json_body={"text": text})
        qs = _normalize_questions(parsed.get("questions", []),
                                  paper=paper, subject=subject)
        notice = ""
        if not qs:
            for ln in text.splitlines():
                if ln.strip():
                    notice = ln.strip().lstrip("> ").strip()
                    break
        return {"questions": qs, "notice": notice}
    except Exception:
        return {"questions": [], "notice": ""}


def get_prelims_hint(question, correct_answer="", student_answer=""):
    options = []
    if student_answer:
        options.append(str(student_answer))
    if correct_answer:
        options.append(str(correct_answer))
    body = {
        "question": question,
        "options": options or [str(correct_answer)],
        "answer": str(correct_answer),
    }
    return _stream_post("/pyq/explain", json_body=body)
