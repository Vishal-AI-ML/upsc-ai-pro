import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import time as _time
from timer_component import mains_answer_block

import streamlit as st
from streamlit_autorefresh import st_autorefresh
from streamlit_pdf_viewer import pdf_viewer
from auth_gate import require_login, render_logout
from history_client import render_history_page, save_exchange


def _sstream(gen, msg="Generating response…"):
    """Stream LLM output with a loading spinner so user ko activity dikhe."""
    with st.spinner(msg):
        return st.write_stream(gen)

# ── Agents ────────────────────────────────────────────────
from api_client import (
    mentor_reply,
    send_feedback,
    generate_plan,
    extract_video_id, get_transcript, generate_notes,
    create_vector_store_for_lecture, ask_lecture,
    evaluate_answer, evaluate_mains, get_model_answer,
    get_classes, get_subjects, get_chapters,
    read_chapter_pdf, make_db, make_notes, ask_ncert,
    read_uploaded_pdf, make_upload_db, make_upload_notes, ask_upload,
    get_daily_ca, get_editorial, get_monthly_summary,
    get_editorial_topics, get_available_dates, get_available_months,
    generate_ai_questions, get_subjects_for_paper,
    parse_pasted_question, get_prelims_hint,
    upload_pyq_bank, pyq_bank_status, generate_bank_questions, clear_pyq_bank,
    generate_lecture_questions,
)

# ─────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────

st.set_page_config(
    page_title="UPSC AI",
    layout="wide",
    initial_sidebar_state="expanded",
    page_icon="🧠",
)

# ─────────────────────────────────────────
# CSS
# ─────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600;700;800&family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&display=swap');

:root {
    --bg: #f0f2f9;
    --surface: #ffffff;
    --surface2: #f7f8fd;
    --border: #e2e6f3;
    --border-hover: #b8c4f8;
    --blue: #4361ee;
    --blue-light: #eef0fd;
    --blue-glow: rgba(67,97,238,0.18);
    --purple: #7c3aed;
    --pink: #db2777;
    --green: #059669;
    --text: #0f1225;
    --text-2: #4a5180;
    --text-3: #9099c0;
    --radius: 16px;
    --radius-lg: 24px;
    --shadow-sm: 0 1px 4px rgba(15,18,37,0.06);
    --shadow-md: 0 4px 20px rgba(15,18,37,0.08);
    --shadow-lg: 0 12px 48px rgba(67,97,238,0.14);
    --shadow-xl: 0 24px 80px rgba(67,97,238,0.18);
}

*, *::before, *::after { box-sizing: border-box; }
html, body, .stApp {
    background: var(--bg) !important;
    font-family: 'DM Sans', sans-serif;
    color: var(--text);
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 2.5rem 4rem 2.5rem !important; max-width: 1400px !important; }

::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #d0d5ee; border-radius: 99px; }
::-webkit-scrollbar-thumb:hover { background: var(--blue); }

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(16px); }
    to   { opacity: 1; transform: translateY(0); }
}
.stApp > div { animation: fadeUp 0.4s ease both; }

.topbar {
    display: flex; align-items: center;
    padding: 28px 0 18px 0;
    border-bottom: 1.5px solid var(--border);
    margin-bottom: 28px; gap: 14px;
}
.logo-icon {
    width: 44px; height: 44px;
    background: linear-gradient(135deg, var(--blue), var(--purple));
    border-radius: 14px;
    display: flex; align-items: center; justify-content: center;
    font-size: 22px;
    box-shadow: 0 6px 20px var(--blue-glow);
    flex-shrink: 0;
}
.logo-text {
    font-family: 'Sora', sans-serif;
    font-size: 24px; font-weight: 800;
    color: var(--text); letter-spacing: -0.8px;
}
.logo-text span { color: var(--blue); }
.logo-inline { display: flex; align-items: center; gap: 10px; }

.stButton > button {
    background: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    color: var(--text-2) !important;
    border-radius: 12px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    padding: 10px 8px !important;
    height: 42px !important;
    white-space: nowrap !important;
    transition: all 0.2s cubic-bezier(0.34,1.2,0.64,1) !important;
    box-shadow: var(--shadow-sm) !important;
    line-height: 1 !important;
}
.stButton > button:hover {
    background: var(--blue) !important;
    border-color: var(--blue) !important;
    color: white !important;
    box-shadow: 0 6px 20px var(--blue-glow) !important;
    transform: translateY(-2px) scale(1.02) !important;
}
.stButton > button:active { transform: translateY(0) scale(0.98) !important; }

hr {
    border: none !important;
    height: 1.5px !important;
    background: linear-gradient(90deg, transparent, var(--border), transparent) !important;
    margin: 24px 0 !important;
}

@keyframes cardIn {
    from { opacity: 0; transform: translateY(20px) scale(0.97); }
    to   { opacity: 1; transform: translateY(0) scale(1); }
}
.feat-card {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 28px 24px 24px;
    transition: all 0.28s cubic-bezier(0.34, 1.4, 0.64, 1);
    position: relative; overflow: hidden;
    animation: cardIn 0.5s ease both;
    box-shadow: var(--shadow-sm);
    height: 200px;
    display: flex; flex-direction: column;
}
.feat-card::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--blue), var(--purple), var(--pink));
    background-size: 200% 100%;
    opacity: 0; transition: opacity 0.3s;
}
.feat-card:hover {
    border-color: var(--border-hover);
    box-shadow: var(--shadow-xl);
    transform: translateY(-6px) scale(1.015);
}
.feat-card:hover::before { opacity: 1; }
.feat-top { display: flex; align-items: center; gap: 14px; margin-bottom: 14px; }
.feat-icon-wrap {
    width: 44px; height: 44px; flex-shrink: 0;
    background: linear-gradient(135deg, #eef1fd, #dde4ff);
    border-radius: 14px;
    display: flex; align-items: center; justify-content: center;
    font-size: 22px;
    box-shadow: 0 4px 12px rgba(67,97,238,0.14);
    transition: all 0.3s cubic-bezier(0.34,1.56,0.64,1);
}
.feat-card:hover .feat-icon-wrap { transform: scale(1.15) rotate(-6deg); }
.feat-title { font-family: 'Sora', sans-serif; font-size: 15px; font-weight: 700; color: var(--text); }
.feat-step { font-size: 10px; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; color: var(--blue); margin-top: 2px; }
.feat-desc { font-size: 12.5px; color: var(--text-3); line-height: 1.6; flex: 1; }

.pg-eyebrow {
    font-size: 10px; font-weight: 700; letter-spacing: 3.5px;
    text-transform: uppercase; color: var(--blue);
    margin-bottom: 6px;
    display: flex; align-items: center; gap: 8px;
}
.pg-eyebrow::before {
    content: ''; display: inline-block;
    width: 20px; height: 2px;
    background: var(--blue); border-radius: 2px;
}
.pg-title {
    font-family: 'Sora', sans-serif;
    font-size: 32px; font-weight: 800; color: var(--text);
    letter-spacing: -0.8px; margin-bottom: 24px; line-height: 1.2;
}
.sec-label {
    font-size: 10px; font-weight: 700; letter-spacing: 2.5px;
    text-transform: uppercase; color: var(--text-3);
    margin-bottom: 12px; padding-bottom: 10px;
    border-bottom: 1.5px solid var(--border);
}

.stSelectbox > div > div {
    background: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 12px !important; color: var(--text) !important;
    font-size: 14px !important; box-shadow: var(--shadow-sm) !important;
}
.stSelectbox label {
    color: var(--text-3) !important; font-size: 11px !important;
    font-weight: 700 !important; letter-spacing: 1px !important;
    text-transform: uppercase !important;
}
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 12px !important; color: var(--text) !important;
    font-size: 14px !important; box-shadow: var(--shadow-sm) !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: var(--blue) !important;
    box-shadow: 0 0 0 3px rgba(67,97,238,0.1) !important;
}
.stTextInput label, .stTextArea label {
    color: var(--text-3) !important; font-size: 11px !important;
    font-weight: 700 !important; letter-spacing: 1px !important;
    text-transform: uppercase !important;
}
.stFileUploader > div {
    background: var(--surface) !important;
    border: 2px dashed var(--border) !important;
    border-radius: var(--radius) !important;
}
.stFileUploader > div:hover { border-color: var(--blue) !important; }
.stChatInput > div {
    background: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 16px !important;
    box-shadow: var(--shadow-md) !important;
}
.stChatInput > div:focus-within {
    border-color: var(--blue) !important;
    box-shadow: 0 0 0 3px rgba(67,97,238,0.1), var(--shadow-md) !important;
}
@keyframes msgIn {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}
.stChatMessage {
    background: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 16px !important;
    margin-bottom: 10px !important;
    box-shadow: var(--shadow-sm) !important;
    animation: msgIn 0.3s ease both !important;
}
[data-testid="chatAvatarIcon-user"] {
    background: linear-gradient(135deg, var(--blue), var(--purple)) !important;
    border-radius: 50% !important;
}
[data-testid="chatAvatarIcon-assistant"] {
    background: linear-gradient(135deg, #059669, #34d399) !important;
    border-radius: 50% !important;
}
.stSpinner > div { border-top-color: var(--blue) !important; }
.stAlert {
    background: var(--blue-light) !important;
    border: 1.5px solid #c7d0f8 !important;
    border-radius: var(--radius) !important;
}
@keyframes float {
    0%, 100% { transform: translateY(0); }
    50%       { transform: translateY(-8px); }
}
.empty-state { text-align: center; padding: 80px 0; }
.empty-state .es-icon { font-size: 52px; margin-bottom: 16px; display: block; animation: float 3s ease-in-out infinite; }
.empty-state .es-text { font-size: 16px; font-weight: 700; color: #6b748a; }
.empty-state .es-sub  { font-size: 13px; margin-top: 8px; color: #b0b8d8; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────

# Login gate (auth_gate.py) - yahan se aage poori app gated hai
require_login()

OPTIONAL_SUBJECTS = [
    "Not decided yet",
    "History", "Geography", "Political Science & International Relations",
    "Sociology", "Philosophy", "Psychology", "Public Administration",
    "Economics", "Anthropology",
    "Hindi Literature", "English Literature", "Urdu Literature",
    "Sanskrit Literature", "Tamil Literature", "Telugu Literature",
    "Kannada Literature", "Malayalam Literature", "Bengali Literature",
    "Marathi Literature", "Gujarati Literature", "Odia Literature",
    "Punjabi Literature", "Assamese Literature", "Maithili Literature",
    "Mathematics", "Statistics", "Physics", "Chemistry",
    "Botany", "Zoology", "Agriculture",
    "Animal Husbandry & Veterinary Science", "Geology",
    "Mechanical Engineering", "Electrical Engineering", "Civil Engineering",
    "Medical Science", "Commerce & Accountancy", "Management", "Law",
    "Other",
]

GS_WEAK_AREAS = [
    "Not specified",
    "Ancient Indian History", "Medieval Indian History", "Modern Indian History",
    "Post-Independence India", "World History", "Indian Art & Culture",
    "Indian & World Geography (Physical)", "Indian & World Geography (Human & Economic)",
    "Indian Society & Social Issues",
    "Indian Polity & Constitution", "Governance & Public Policy",
    "Social Justice", "International Relations",
    "Indian Economy", "Agriculture & Food Security",
    "Science & Technology", "Environment & Ecology",
    "Disaster Management", "Internal Security",
    "Ethics & Integrity", "Case Studies (Ethics Paper)",
    "Current Affairs", "CSAT (Paper 2)",
    "Environment & Biodiversity (Prelims)", "Economy (Prelims MCQs)",
    "Answer Writing (Mains)", "Essay Writing",
    "Time Management in Exam", "Revision & Retention",
    "Optional Subject", "Other",
]

# ─────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────

if "page" not in st.session_state:
    st.session_state.page = "home"

# ─────────────────────────────────────────
# DARK MODE
# ─────────────────────────────────────────
_DARK_CSS = """
<style id="upsc-dark">
:root {
    --bg: #0a0c14;
    --surface: #161b2e;
    --surface2: #1c2238;
    --border: #2a3350;
    --border-hover: #4361ee;
    --blue-light: #1a2240;
    --text: #eef1fb;
    --text-2: #c3cbe8;
    --text-3: #8b93b8;
    --shadow-sm: 0 2px 10px rgba(0,0,0,0.45);
    --shadow-md: 0 10px 34px rgba(0,0,0,0.55);
    --shadow-lg: 0 24px 70px rgba(0,0,0,0.62);
}

/* App backdrop with subtle premium glow */
html, body, .stApp {
    background:
        radial-gradient(1100px 560px at 12% -12%, rgba(67,97,238,0.18), transparent 60%),
        radial-gradient(900px 480px at 100% -5%, rgba(124,58,237,0.16), transparent 55%),
        #0a0c14 !important;
    color: #eef1fb !important;
}
section[data-testid="stSidebar"] { background: #0d1019 !important; }
section[data-testid="stSidebar"] * { color: #eef1fb !important; }

/* Glassy cards from inline light backgrounds */
[style*="background:white"], [style*="background:#fff"], [style*="background: #fff"],
[style*="background:#ffffff"], [style*="background:#f7f8fd"], [style*="background:#f0f2f9"],
[style*="background:#eef1fd"], [style*="background:#eef0fd"], [style*="background:#eefbf3"],
[style*="background:#eef3ff"] {
    background: linear-gradient(160deg, rgba(36,44,72,0.78), rgba(18,23,40,0.82)) !important;
    backdrop-filter: blur(14px) !important;
    -webkit-backdrop-filter: blur(14px) !important;
    border-color: rgba(124,144,224,0.16) !important;
    box-shadow: 0 10px 34px rgba(0,0,0,0.45) !important;
}
/* warm highlight cards keep a subtle amber tint */
[style*="background:#fff8e6"] {
    background: linear-gradient(160deg, rgba(122,92,32,0.32), rgba(40,32,14,0.6)) !important;
    border-color: rgba(252,211,77,0.25) !important;
}
/* light pill/badge backgrounds */
[style*="#e8ecf8"] { background-color: rgba(124,144,224,0.12) !important; }

/* dark text -> light */
[style*="color:#1e2235"], [style*="color:#0f1225"], [style*="color:#4a5180"],
[style*="color:#6b7490"], [style*="color:#9099c0"], [style*="color:#6b748a"],
[style*="color:#8891b0"], [style*="color:#b0b8d8"] { color: #dfe4f5 !important; }

/* borders */
[style*="solid #e8ecf8"], [style*="solid #e2e6f3"], [style*="solid #c7d0f8"],
[style*="solid #dde4ff"], [style*="solid #e4eaf7"], [style*="solid #d0d5ee"] {
    border-color: rgba(124,144,224,0.18) !important;
}

/* Buttons -> glassy with gradient hover */
.stButton > button {
    background: linear-gradient(160deg, rgba(42,50,82,0.62), rgba(22,27,46,0.72)) !important;
    border: 1px solid rgba(124,144,224,0.18) !important;
    color: #c3cbe8 !important;
    backdrop-filter: blur(8px) !important;
    -webkit-backdrop-filter: blur(8px) !important;
}
.stButton > button:hover {
    background: linear-gradient(160deg, #4361ee, #7c3aed) !important;
    border-color: transparent !important;
    color: #ffffff !important;
    box-shadow: 0 8px 24px rgba(67,97,238,0.42) !important;
}

/* Inputs / selects / textareas */
input, textarea, [data-baseweb="input"] input, [data-baseweb="textarea"] textarea,
[data-baseweb="select"] > div {
    background: rgba(18,23,40,0.85) !important;
    color: #eef1fb !important;
    border-color: rgba(124,144,224,0.18) !important;
}
input:focus, textarea:focus { border-color: #4361ee !important; }

/* Chat bubbles */
[data-testid="stChatMessage"] {
    background: linear-gradient(160deg, rgba(36,44,72,0.7), rgba(18,23,40,0.78)) !important;
    border: 1px solid rgba(124,144,224,0.12) !important;
    border-radius: 16px !important;
    backdrop-filter: blur(10px) !important;
    -webkit-backdrop-filter: blur(10px) !important;
}
code, pre { background: #0d1019 !important; color: #eef1fb !important; }
.stDataFrame, .stTable { background: #161b2e !important; color: #eef1fb !important; }
hr { border-color: rgba(124,144,224,0.12) !important; }
::-webkit-scrollbar-thumb { background: #2a3350 !important; }
</style>
"""

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

# ─────────────────────────────────────────
# TOPBAR
# ─────────────────────────────────────────

logo_col, _sp, theme_col, logout_col = st.columns([2, 5.4, 1.1, 1], vertical_alignment="center")
with logo_col:
    st.markdown("""
    <div class='logo-inline'>
        <div class='logo-icon'>🧠</div>
        <div class='logo-text'>UPSC<span>AI</span></div>
    </div>
    """, unsafe_allow_html=True)
with theme_col:
    st.session_state.dark_mode = st.toggle(
        "🌙 Dark", value=st.session_state.dark_mode, key="dark_toggle"
    )
with logout_col:
    render_logout()

if st.session_state.dark_mode:
    st.markdown(_DARK_CSS, unsafe_allow_html=True)

st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)
nav_col = st.container()
with nav_col:
    n1,n2,n3,n4,n5,n6,n7,n8,n9,n10 = st.columns(10)
    nav_items = [
        (n1, "🏠 Home",    "home"),
        (n2, "🧠 Mentor",  "mentor"),
        (n3, "📝 Planner", "planner"),
        (n4, "📚 NCERT",   "ncert"),
        (n5, "🎥 Lecture", "lecture"),
        (n6, "📰 CA",      "ca"),
        (n7, "📄 PDFs",    "upload"),
        (n8, "📝 PYQ",     "pyq"),
        (n9, "✍️ Eval",    "eval"),
        (n10, "💬 History", "history"),
    ]
    for col, label, page_key in nav_items:
        with col:
            if st.button(label, use_container_width=True, key=f"nav_{page_key}"):
                st.session_state.page = page_key

st.markdown("<div style='height:1px;background:rgba(124,144,224,0.18);margin:10px 0 4px 0;'></div>", unsafe_allow_html=True)

# ─────────────────────────────────────────
# HELPER — render notes with mindmap
# ─────────────────────────────────────────

def _render_notes_with_mindmap(notes: str, mindmap_html: str, questions_html: str = "") -> None:
    import streamlit.components.v1 as components

    MM_MARKER = "## 🗺️ Mind Map"
    QQ_MARKER = "## ❓ Probable Exam Questions"
    AFTER_MM  = "## ✍️ Mains"
    AFTER_QQ  = "## 📌 Last Minute"

    if MM_MARKER in notes:
        before_mm = notes[:notes.index(MM_MARKER)]
        rest = notes[notes.index(MM_MARKER) + len(MM_MARKER):]
        if AFTER_MM in rest:
            rest = rest[rest.index(AFTER_MM):]
    else:
        before_mm = notes
        rest = ""

    if QQ_MARKER in rest:
        before_qq = rest[:rest.index(QQ_MARKER)]
        after_qq  = rest[rest.index(QQ_MARKER) + len(QQ_MARKER):]
        if AFTER_QQ in after_qq:
            after_qq = after_qq[after_qq.index(AFTER_QQ):]
    else:
        before_qq = rest
        after_qq  = ""

    st.markdown(before_mm)
    if mindmap_html:
        st.markdown("### 🗺️ Mind Map")
        components.html(mindmap_html, height=420, scrolling=True)
    st.markdown(before_qq)
    if questions_html:
        st.markdown("### ❓ Probable Exam Questions")
        components.html(questions_html, height=950, scrolling=True)
    st.markdown(after_qq)


# ─────────────────────────────────────────
# QUESTION SESSION RENDERER
# ─────────────────────────────────────────

def _render_question_session(qs: list):
    idx   = st.session_state.pyq_idx
    total = len(qs)
    q     = qs[idx]
    score = st.session_state.pyq_score

    progress = idx / total
    st.markdown(f"""
    <div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;'>
        <span style='font-size:12px;color:#6b7490;font-weight:600;'>Question {idx+1} of {total}</span>
        <span style='font-size:12px;'>
            <span style='color:#059669;font-weight:700;'>✓ {score["correct"]}</span>&nbsp;&nbsp;
            <span style='color:#dc2626;font-weight:700;'>✗ {score["wrong"]}</span>&nbsp;&nbsp;
            <span style='color:#9099c0;'>Left: {total - score["total"]}</span>
        </span>
    </div>
    <div style='height:6px;background:#e8ecf8;border-radius:99px;margin-bottom:20px;'>
        <div style='height:6px;background:linear-gradient(90deg,#4361ee,#7c3aed);
        border-radius:99px;width:{int(progress*100)}%;'></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style='background:white;border:1.5px solid #e8ecf8;border-radius:16px;
    padding:24px 28px;margin-bottom:20px;border-top:3px solid #4361ee;
    box-shadow:0 2px 12px rgba(15,18,37,.06);'>
        <div style='display:flex;gap:10px;flex-wrap:wrap;margin-bottom:14px;'>
            <span style='font-size:10px;font-weight:800;letter-spacing:1.5px;text-transform:uppercase;
            background:#eef1fd;color:#4361ee;border:1px solid #c7d0f8;padding:3px 10px;border-radius:20px;'>{q.get("paper","")}</span>
            <span style='font-size:10px;font-weight:700;background:#f7f8fd;color:#6b7490;
            border:1px solid #e8ecf8;padding:3px 10px;border-radius:20px;'>{q.get("subject","")}</span>
            <span style='font-size:10px;font-weight:700;background:#fff8e6;color:#92400e;
            border:1px solid #fcd34d;padding:3px 10px;border-radius:20px;'>🤖 AI Practice</span>
        </div>
        <div style='font-size:15px;font-weight:600;color:#1e2235;line-height:1.9;
        white-space:pre-line;'>{q.get("question","")}</div>
        <div style='margin-top:14px;font-size:11.5px;color:#9099c0;'>
            📖 <em>{q.get("ncert_ref","")}</em>
        </div>
    </div>
    """, unsafe_allow_html=True)

    q_type = st.session_state.pyq_type

    # ── Prelims ──
    if q_type == "Prelims":
        options     = q.get("options") or []
        correct_idx = q.get("answer_idx", 0)
        correct_ans = q.get("answer", "")
        sel         = st.session_state.pyq_selected_opt
        revealed    = st.session_state.pyq_revealed

        if not revealed:
            for i, opt in enumerate(options):
                if st.button(f"{chr(65+i)}.  {opt}", key=f"ai_opt_{idx}_{i}", use_container_width=True):
                    st.session_state.pyq_selected_opt = i
                    st.rerun()

            if sel is not None:
                st.markdown(f"""
                <div style='background:#eef1fd;border:2px solid #4361ee;border-radius:10px;
                padding:10px 16px;font-size:13px;color:#4361ee;font-weight:700;margin:8px 0;'>
                    ✓ Selected: {chr(65+sel)}. {options[sel]}
                </div>
                """, unsafe_allow_html=True)

            st.write("")
            sub1, _ = st.columns([1, 4])
            with sub1:
                if st.button("✅ Submit Answer", use_container_width=True,
                             disabled=sel is None, key=f"ai_sub_{idx}"):
                    is_correct = (sel == correct_idx)
                    st.session_state.pyq_revealed = True
                    st.session_state.pyq_score["total"] += 1
                    if is_correct:
                        st.session_state.pyq_score["correct"] += 1
                    else:
                        st.session_state.pyq_score["wrong"] += 1
                    st.rerun()
        else:
            sel = st.session_state.pyq_selected_opt
            for i, opt in enumerate(options):
                label = f"{chr(65+i)}.  {opt}"
                if i == correct_idx and i == sel:
                    st.success(f"✓ {label}  — Correct! ✨")
                elif i == correct_idx:
                    st.success(f"✓ {label}  — Correct Answer")
                elif i == sel:
                    st.error(f"✗ {label}  — Your choice")
                else:
                    st.markdown(f"<div style='padding:9px 14px;background:#f7f8fd;border:1.5px solid #e8ecf8;border-radius:10px;font-size:13px;color:#9099c0;margin-bottom:6px;'>{label}</div>", unsafe_allow_html=True)

            explanation = q.get("explanation", "")
            if explanation:
                st.markdown(f"""
                <div style='background:#eefbf3;border:1.5px solid #a7f3d0;border-radius:12px;
                padding:14px 18px;margin-top:12px;'>
                    <div style='font-size:10px;font-weight:800;letter-spacing:2px;text-transform:uppercase;
                    color:#059669;margin-bottom:6px;'>💡 Explanation</div>
                    <div style='font-size:13px;color:#065f46;line-height:1.7;'>{explanation}</div>
                </div>
                """, unsafe_allow_html=True)

            if sel is not None and sel != correct_idx:
                if not st.session_state.pyq_hint_shown:
                    if st.button("🤖 Get AI Deep Explanation", key=f"ai_hint_{idx}"):
                        st.session_state.pyq_hint_shown = True
                        st.rerun()
                else:
                    st.markdown("**🤖 AI Deep Explanation:**")
                    _sstream(get_prelims_hint(
                        question=q.get("question", ""),
                        correct_answer=correct_ans,
                        student_answer=options[sel] if sel < len(options) else "Unknown",
                    ))

            st.write("")
            nc1, _ = st.columns([1, 4])
            with nc1:
                if st.button("⏭️ Next Question", use_container_width=True, key=f"ai_next_{idx}"):
                    if idx + 1 < total:
                        st.session_state.pyq_idx          += 1
                        st.session_state.pyq_revealed     = False
                        st.session_state.pyq_selected_opt = None
                        st.session_state.pyq_hint_shown   = False
                    else:
                        st.balloons()
                        final = st.session_state.pyq_score
                        st.success(f"🎉 Session done! Score: {final['correct']}/{total} ({int(final['correct']/total*100)}%)")
                    st.rerun()

    # ── Mains ──
    else:
        marks      = q.get("marks", 10)
        word_limit = q.get("word_limit", 150)
        time_min   = q.get("time_minutes", 7)
        keywords   = q.get("keywords", [])
        q_text     = q.get("question", "")

        if keywords:
            kw_html = " ".join([
                f"<span style='font-size:11px;font-weight:700;background:#eef1fd;color:#4361ee;"
                f"border:1px solid #c7d0f8;padding:3px 10px;border-radius:20px;'>{k}</span>"
                for k in keywords
            ])
            st.markdown(f"""
            <div style='background:#f7f8fd;border:1.5px solid #e8ecf8;border-radius:12px;
            padding:12px 16px;margin-bottom:14px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;'>
                <span style='font-size:11px;color:#9099c0;font-weight:700;'>Include:</span>{kw_html}
            </div>
            """, unsafe_allow_html=True)

        mains_answer_block(
            component_key=f"ai_mains_{idx}",
            word_limit=word_limit,
            time_minutes=time_min,
            marks=marks,
            placeholder=f"Write your {word_limit}-word answer...",
            question=q_text,
            keywords=keywords,
            evaluate_fn=evaluate_mains,
        )

        st.write("")
        if st.button("⏭️ Next Question", key=f"ai_next_m_{idx}"):
            if idx + 1 < total:
                st.session_state.pyq_idx = idx + 1
                for sk in [f"_timer_ai_mains_{idx}", f"_ans_ai_mains_{idx}",
                           f"_wl_done_ai_mains_{idx}", f"_eval_ai_mains_{idx}"]:
                    st.session_state.pop(sk, None)
            else:
                st.balloons()
                st.success("🎉 All Mains questions done! Great practice session.")
            st.rerun()


# =========================================================
# 🏠 HOME
# =========================================================

if st.session_state.page == "home":

    st.markdown("""
    <div style="text-align:center; padding: 6px 0 28px 0;">
        <div style="display:inline-block;background:#eef1fd;border:1.5px solid #c7d0f8;color:#4361ee;font-size:11px;font-weight:700;letter-spacing:3px;text-transform:uppercase;padding:6px 18px;border-radius:20px;margin-bottom:20px;">✦ AI-Powered UPSC Preparation ✦</div>
        <div style="font-family:'Sora',sans-serif;font-size:48px;font-weight:900;color:#0f1225;line-height:1.1;margin-bottom:16px;">Crack UPSC with the Power of<br><span style='color:#4361ee;'>Artificial Intelligence</span></div>
        <div style="color:#6b7490;font-size:15px;line-height:1.75;max-width:520px;margin:0 auto 36px auto;">From strategy to answer evaluation — every tool you need, in the right order.</div>
    </div>
    """, unsafe_allow_html=True)

    s1, s2, s3, s4 = st.columns(4)
    for col, num, label in [
        (s1, "8",    "AI Tools"),
        (s2, "100%", "Free & Local"),
        (s3, "∞",    "Study Hours"),
        (s4, "24/7", "AI Mentor"),
    ]:
        with col:
            st.markdown(f"""
            <div style="background:white;border:1.5px solid #e4eaf7;border-radius:14px;padding:20px;text-align:center;box-shadow:0 2px 8px rgba(67,97,238,0.06);">
                <div style="font-family:'Sora',sans-serif;font-size:32px;font-weight:900;color:#4361ee;">{num}</div>
                <div style="color:#8891b0;font-size:11px;letter-spacing:1.5px;text-transform:uppercase;margin-top:6px;font-weight:700;">{label}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:2px;background:linear-gradient(90deg,transparent,#c7d0f8,transparent);margin:36px 0 28px 0;'></div>", unsafe_allow_html=True)
    st.markdown("<div style='text-align:center;font-size:11px;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:#4361ee;margin-bottom:24px;'>— Your Study Journey — Follow This Order —</div>", unsafe_allow_html=True)

    r1c1, r1c2, r1c3, r1c4 = st.columns(4)
    for col, icon, step, title, desc in [
        (r1c1, "🧠", "Step 1", "AI Mentor",   "Start here. Get strategy, clear doubts, understand your roadmap before anything else."),
        (r1c2, "📝", "Step 2", "Planner",      "Build your personalized study plan based on target year, daily hours and weak areas."),
        (r1c3, "📚", "Step 3", "NCERT Study",  "Build your foundation chapter by chapter with AI notes and RAG-powered chat."),
        (r1c4, "🎥", "Step 4", "Lecture AI",   "Reinforce concepts via YouTube lectures. Get structured notes and Q&A from any video."),
    ]:
        with col:
            st.markdown(f"""
            <div class='feat-card'>
                <div class='feat-top'>
                    <div class='feat-icon-wrap'>{icon}</div>
                    <div><div class='feat-step'>{step}</div><div class='feat-title'>{title}</div></div>
                </div>
                <div class='feat-desc'>{desc}</div>
            </div>""", unsafe_allow_html=True)

    st.write("")

    r2c1, r2c2, r2c3, r2c4 = st.columns(4)
    for col, icon, step, title, desc in [
        (r2c1, "📰", "Step 5", "Current Affairs", "Stay updated daily with AI-curated news, editorials and monthly digests."),
        (r2c2, "📄", "Step 6", "My PDFs",         "Upload Laxmikanth, Spectrum, Vision notes — get AI notes and chat with your material."),
        (r2c3, "📝", "Step 7", "PYQ Practice",    "Solve real UPSC PYQs — Prelims MCQs and Mains answers. AI evaluates instantly."),
        (r2c4, "✍️", "Step 8", "Evaluator",       "Write UPSC answers and get instant AI feedback on structure, content and marks."),
    ]:
        with col:
            st.markdown(f"""
            <div class='feat-card'>
                <div class='feat-top'>
                    <div class='feat-icon-wrap'>{icon}</div>
                    <div><div class='feat-step'>{step}</div><div class='feat-title'>{title}</div></div>
                </div>
                <div class='feat-desc'>{desc}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:2px;background:linear-gradient(90deg,transparent,#c7d0f8,transparent);margin:32px 0 20px 0;'></div>", unsafe_allow_html=True)
    st.markdown("<div style='text-align:center;color:#9099c0;font-size:13px;'>Use the navigation bar above — follow Steps 1 to 8 for best results.</div>", unsafe_allow_html=True)


# =========================================================
# 🧠 MENTOR
# =========================================================

elif st.session_state.page == "history":
    render_history_page()


elif st.session_state.page == "mentor":

    st.markdown("<div class='pg-eyebrow'>Step 1 — Strategy & Guidance</div><div class='pg-title'>🧠 AI Mentor</div>", unsafe_allow_html=True)

    if "mentor_chat" not in st.session_state:
        st.session_state.mentor_chat = []

    def _mentor_feedback_ui(idx):
        chat = st.session_state.mentor_chat
        if idx >= len(chat) or chat[idx]["role"] != "assistant":
            return
        answer = chat[idx]["content"]
        question = chat[idx - 1]["content"] if idx > 0 and chat[idx - 1]["role"] == "user" else ""
        rated = st.session_state.setdefault("mentor_fb", {})
        if idx in rated:
            st.caption("👍 Thanks for the feedback!" if rated[idx] == "up" else "👎 Thanks — we'll improve this.")
            return
        c1, c2, _sp = st.columns([1, 1, 10])
        if c1.button("👍", key=f"fb_up_{idx}", help="Helpful answer"):
            send_feedback("up", question=question, answer=answer)
            rated[idx] = "up"
            st.rerun()
        if c2.button("👎", key=f"fb_down_{idx}", help="Needs improvement"):
            send_feedback("down", question=question, answer=answer)
            rated[idx] = "down"
            st.rerun()

    if not st.session_state.mentor_chat:
        st.markdown("""<div class='empty-state'>
            <span class='es-icon'>🎓</span>
            <div class='es-text'>Your AI Mentor is ready</div>
            <div class='es-sub'>Ask about strategy, syllabus, weak areas, motivation — anything UPSC</div>
        </div>""", unsafe_allow_html=True)

    for i, m in enumerate(st.session_state.mentor_chat):
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            if m["role"] == "assistant":
                _mentor_feedback_ui(i)

    if q := st.chat_input("Ask your mentor anything"):
        st.session_state.mentor_chat.append({"role": "user", "content": q})
        with st.chat_message("user"):
            st.markdown(q)
        with st.chat_message("assistant"):
            ans = _sstream(mentor_reply(
                question=q,
                chat_history=st.session_state.mentor_chat[:-1],
            ))
        st.session_state.mentor_chat.append({"role": "assistant", "content": ans})
        st.session_state.mentor_conv_id = save_exchange("mentor", q, ans, st.session_state.get("mentor_conv_id"), title=q[:50])
        st.rerun()  # fb-rerun


# =========================================================
# 📝 PLANNER
# =========================================================

elif st.session_state.page == "planner":

    st.markdown("<div class='pg-eyebrow'>Step 2 — Personalized Roadmap</div><div class='pg-title'>📝 Study Planner</div>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1: year    = st.selectbox("Attempt Year",   ["2026", "2027", "2028", "2029"])
    with c2: hrs     = st.selectbox("Daily Hours",    ["2-4", "4-6", "6-8", "8-10"])
    with c3: attempt = st.selectbox("Attempt Number", ["1", "2", "3", "4", "5", "6"])

    st.write("")
    c4, c5 = st.columns(2)
    with c4:
        optional_choice = st.selectbox("Optional Subject", OPTIONAL_SUBJECTS)
        if optional_choice == "Other":
            optional_custom = st.text_input("Specify optional", placeholder="e.g. Kashmiri Literature")
            optional = optional_custom.strip() if optional_custom.strip() else "Other"
        elif optional_choice == "Not decided yet":
            optional = "Not decided"
        else:
            optional = optional_choice

    with c5:
        weak_choice = st.selectbox("Primary Weak Area", GS_WEAK_AREAS)
        if weak_choice == "Other":
            weak_custom = st.text_input("Specify weak area", placeholder="e.g. Map-based questions")
            weak = weak_custom.strip() if weak_custom.strip() else "Other"
        elif weak_choice == "Not specified":
            weak = "Not specified"
        else:
            weak = weak_choice

    st.write("")
    with st.expander("➕ Add secondary weak area (optional)"):
        weak2_choice = st.selectbox("Secondary Weak Area", ["None"] + GS_WEAK_AREAS[1:])
        if weak2_choice == "Other":
            weak2_custom = st.text_input("Specify secondary weak area")
            weak2 = weak2_custom.strip() if weak2_custom.strip() else ""
        elif weak2_choice == "None":
            weak2 = ""
        else:
            weak2 = weak2_choice
        if weak2:
            weak = f"{weak}, {weak2}"

    st.write("")
    if st.button("🗓️  Generate My Study Plan"):
        st.divider()
        st.markdown("<div class='sec-label'>📋 Your Study Plan</div>", unsafe_allow_html=True)
        with st.container(height=600, border=True):
            _sstream(generate_plan(year, hrs, optional, weak, attempt))


# =========================================================
# 📚 NCERT
# =========================================================

elif st.session_state.page == "ncert":

    st.markdown("<div class='pg-eyebrow'>Step 3 — Foundation Building</div><div class='pg-title'>📚 NCERT AI Study</div>", unsafe_allow_html=True)

    classes = get_classes()
    if not classes:
        st.error("⚠️ Put NCERT PDFs inside data/ncert/")
        st.stop()

    c1, c2, c3 = st.columns(3)
    with c1: cl   = st.selectbox("Class",   classes)
    with c2: sub  = st.selectbox("Subject", get_subjects(cl))
    with c3: chap = st.selectbox("Chapter", get_chapters(cl, sub))

    st.write("")
    if st.button("🚀  Generate Study Session"):
        for k in ["chapter_path","ncert_db","ncert_notes","ncert_mindmap",
                  "ncert_questions","ncert_chat","ncert_class","ncert_subject","ncert_chapter"]:
            st.session_state.pop(k, None)

        try:
            with st.spinner("Reading chapter..."):
                text, path = read_chapter_pdf(cl, sub, chap)
            with st.spinner("Generating notes, mind map and questions..."):
                notes, mindmap_html, questions_html = make_notes(text, class_name=cl, subject=sub)
                db = make_db(text, class_name=cl, subject=sub, chapter=chap)

            st.session_state.chapter_path    = path
            st.session_state.ncert_db        = db
            st.session_state.ncert_notes     = notes
            st.session_state.ncert_mindmap   = mindmap_html
            st.session_state.ncert_questions = questions_html
            st.session_state.ncert_chat      = []
            st.session_state.ncert_class     = cl
            st.session_state.ncert_subject   = sub
            st.session_state.ncert_chapter   = chap
        except Exception as e:
            st.error(f"⚠️ Could not load chapter: {str(e)}")
            st.stop()

    st.divider()

    if "chapter_path" not in st.session_state:
        st.markdown("""<div class='empty-state'>
            <span class='es-icon'>📖</span>
            <div class='es-text'>No chapter loaded yet</div>
            <div class='es-sub'>Select Class, Subject and Chapter above, then click Generate</div>
        </div>""", unsafe_allow_html=True)
    else:
        if "ncert_view" not in st.session_state:
            st.session_state.ncert_view = "split"

        t1, t2, t3, _ = st.columns([1, 1, 1, 5])
        with t1:
            if st.button("📖 Book",  use_container_width=True): st.session_state.ncert_view = "book"
        with t2:
            if st.button("🧠 Notes", use_container_width=True): st.session_state.ncert_view = "notes"
        with t3:
            if st.button("⬛ Split", use_container_width=True): st.session_state.ncert_view = "split"

        st.write("")
        view = st.session_state.ncert_view

        if view == "split":
            left, right = st.columns([1.2, 1])
            with left:
                st.markdown("<div class='sec-label'>📖 Textbook PDF</div>", unsafe_allow_html=True)
                pdf_viewer(st.session_state.chapter_path, height=660)
            with right:
                st.markdown("<div class='sec-label'>🧠 AI Notes</div>", unsafe_allow_html=True)
                with st.container(height=660, border=True):
                    _render_notes_with_mindmap(
                        st.session_state.ncert_notes,
                        st.session_state.get("ncert_mindmap", ""),
                        st.session_state.get("ncert_questions", ""),
                    )
        elif view == "book":
            st.markdown("<div class='sec-label'>📖 Textbook PDF</div>", unsafe_allow_html=True)
            pdf_viewer(st.session_state.chapter_path, height=750)
        elif view == "notes":
            st.markdown("<div class='sec-label'>🧠 AI Notes</div>", unsafe_allow_html=True)
            with st.container(height=750, border=True):
                _render_notes_with_mindmap(
                    st.session_state.ncert_notes,
                    st.session_state.get("ncert_mindmap", ""),
                    st.session_state.get("ncert_questions", ""),
                )

        st.divider()
        st.markdown("<div class='sec-label'>💬 Ask from this Chapter</div>", unsafe_allow_html=True)

        for m in st.session_state.ncert_chat:
            with st.chat_message(m["role"]):
                st.markdown(m["content"])

        if q := st.chat_input("Ask anything from the chapter"):
            st.session_state.ncert_chat.append({"role": "user", "content": q})
            with st.chat_message("user"): st.markdown(q)
            with st.chat_message("assistant"):
                ans = _sstream(ask_ncert(
                    q,
                    st.session_state.ncert_db,
                    class_name=st.session_state.get("ncert_class", ""),
                    subject=st.session_state.get("ncert_subject", ""),
                    chat_history=st.session_state.ncert_chat[:-1],
                ))
            st.session_state.ncert_chat.append({"role": "assistant", "content": ans})
            st.session_state.ncert_conv_id = save_exchange("ncert", q, ans, st.session_state.get("ncert_conv_id"), title=q[:50])


# =========================================================
# 🎥 LECTURE AI
# =========================================================

elif st.session_state.page == "lecture":

    st.markdown("<div class='pg-eyebrow'>Step 4 — Video Learning</div><div class='pg-title'>🎥 Lecture AI</div>", unsafe_allow_html=True)

    url = st.text_input("YouTube Lecture URL", placeholder="https://www.youtube.com/watch?v=...")

    if url and url.strip():
        vid_preview = extract_video_id(url.strip())
        if vid_preview:
            st.markdown(f"""
            <div style='background:#eef1fd;border:1.5px solid #c7d0f8;border-radius:12px;
            padding:10px 16px;margin-top:8px;display:flex;align-items:center;gap:14px;'>
                <img src='https://img.youtube.com/vi/{vid_preview}/mqdefault.jpg'
                     style='width:128px;height:72px;border-radius:8px;object-fit:cover;flex-shrink:0;
                     box-shadow:0 2px 8px rgba(0,0,0,0.12);'>
                <div>
                    <div style='font-size:10px;font-weight:800;letter-spacing:2px;
                    text-transform:uppercase;color:#4361ee;margin-bottom:4px;'>✅ VIDEO DETECTED</div>
                    <div style='font-size:12px;color:#1e2235;font-weight:600;margin-bottom:2px;'>
                        Video ID: {vid_preview}</div>
                    <div style='font-size:11px;color:#9099c0;'>
                        youtube.com/watch?v={vid_preview}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning("⚠️ Invalid YouTube URL — could not detect video. Please check and try again.")

    st.write("")
    medium = st.selectbox("📝 Notes Language", ["English", "Hindi", "Hinglish"], index=0,
                          help="Choose the language for your generated notes")
    if st.button("🚀  Generate Lecture Notes"):
        for k in ["lecture_result","lecture_db","lec_chat"]:
            st.session_state.pop(k, None)

        try:
            vid = extract_video_id(url.strip() if url else "")
            if not vid:
                st.error("⚠️ Invalid YouTube URL. Please check and try again.")
                st.stop()

            with st.spinner("Fetching transcript..."):
                transcript, lang = get_transcript(vid, medium)

            with st.spinner("Generating notes, mind map and questions..."):
                result = generate_notes(transcript, lang)
                db = create_vector_store_for_lecture(result.english_text, video_id=vid)

            st.session_state.lecture_result = result
            st.session_state.lecture_db     = db
            st.session_state.lec_chat       = []

        except Exception as e:
            st.error(f"⚠️ {str(e)}")
            st.stop()

    if "lecture_result" not in st.session_state:
        st.markdown("""<div class='empty-state'>
            <span class='es-icon'>🎬</span>
            <div class='es-text'>No lecture loaded yet</div>
            <div class='es-sub'>Paste a YouTube URL above — thumbnail will preview instantly</div>
        </div>""", unsafe_allow_html=True)

    else:
        result = st.session_state.lecture_result
        topic_info = result.topic_info

        st.divider()
        if topic_info and topic_info.get("topic") != "Unknown":
            subtopics = ", ".join(topic_info.get("subtopics", []))
            st.markdown(f"""
            <div style='background:#eef1fd;border:1.5px solid #c7d0f8;border-radius:12px;
            padding:12px 18px;margin-bottom:16px;display:flex;gap:24px;flex-wrap:wrap;'>
                <span style='font-size:12px;color:#4361ee;font-weight:700;'>📌 {topic_info.get("topic","")}</span>
                <span style='font-size:12px;color:#7c3aed;font-weight:600;'>📋 {topic_info.get("paper","")}</span>
                <span style='font-size:12px;color:#6b7490;'>🔖 {subtopics}</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div class='sec-label'>📋 Lecture Notes</div>", unsafe_allow_html=True)
        with st.container(height=600, border=True):
            _render_notes_with_mindmap(
                result.notes,
                result.mindmap_html,
                result.questions_html,
            )

        st.divider()
        st.markdown("<div class='sec-label'>💬 Ask from this Lecture</div>", unsafe_allow_html=True)

        for m in st.session_state.lec_chat:
            with st.chat_message(m["role"]):
                st.markdown(m["content"])

        if q := st.chat_input("Ask about the lecture"):
            st.session_state.lec_chat.append({"role": "user", "content": q})
            with st.chat_message("user"): st.markdown(q)
            with st.chat_message("assistant"):
                ans = _sstream(ask_lecture(
                    q,
                    st.session_state.lecture_db,
                    topic_info=result.topic_info,
                    chat_history=st.session_state.lec_chat[:-1],
                ))
            st.session_state.lec_chat.append({"role": "assistant", "content": ans})
            st.session_state.lecture_conv_id = save_exchange("lecture", q, ans, st.session_state.get("lecture_conv_id"), title=q[:50])


# =========================================================
# 📰 CURRENT AFFAIRS
# =========================================================

# =========================================================
# 📰 CURRENT AFFAIRS — FIXED
# =========================================================

elif st.session_state.page == "ca":

    st.markdown("<div class='pg-eyebrow'>Step 5 — Stay Updated</div><div class='pg-title'>📰 Current Affairs & Editorials</div>", unsafe_allow_html=True)

    st.markdown(
        "<div id='ca-disclaimer' style='background:#fff8e6;border:1.5px solid #fcd34d;"
        "border-radius:12px;padding:10px 16px;margin-bottom:18px;display:flex;"
        "align-items:flex-start;gap:10px;'>"
        "<span>⚠️</span>"
        "<span style='font-size:12px;color:#92400e;font-weight:600;line-height:1.6;'>"
        "AI-generated current affairs — facts, dates, and figures may be approximate. "
        "Always verify against official sources (PIB, The Hindu, PRS).</span></div>",
        unsafe_allow_html=True,
    )

    for k, v in [("ca_mode","daily"),("ca_content",""),
                 ("ca_editorial",""),("ca_editorial_topic",""),("ca_monthly","")]:
        if k not in st.session_state:
            st.session_state[k] = v

    t1, t2, t3, _ = st.columns([1.2, 1.2, 1.5, 6])
    with t1:
        if st.button("📅 Daily CA",       use_container_width=True): st.session_state.ca_mode = "daily"
    with t2:
        if st.button("📝 Editorials",     use_container_width=True): st.session_state.ca_mode = "editorial"
    with t3:
        if st.button("📚 Monthly Digest", use_container_width=True): st.session_state.ca_mode = "monthly"

    st.divider()
    mode = st.session_state.ca_mode

    # ── Daily CA ──
    if mode == "daily":
        dates = get_available_dates()
        col1, _ = st.columns([2, 5])
        with col1:
            selected = st.selectbox("Date", dates, label_visibility="collapsed")
        st.write("")
        if st.button("🚀 Generate Current Affairs"):
            st.session_state.ca_content = ""
            st.markdown(f"<div class='sec-label'>📰 Current Affairs — {selected}</div>", unsafe_allow_html=True)
            with st.container(height=700, border=True):
                result = _sstream(get_daily_ca(selected))
            st.session_state.ca_content = result

        elif st.session_state.ca_content:
            with st.container(height=700, border=True):
                st.markdown(st.session_state.ca_content)
        else:
            st.markdown("""<div class='empty-state'>
                <span class='es-icon'>📰</span>
                <div class='es-text'>Select a date and generate current affairs</div>
            </div>""", unsafe_allow_html=True)

    # ── Editorials ──
    elif mode == "editorial":
        topics = get_editorial_topics()
        st.markdown("<div style='color:#4a5180;font-size:13px;margin-bottom:16px;line-height:1.7;'>Click any topic for deep AI editorial analysis.</div>", unsafe_allow_html=True)
        cols = st.columns(3)
        _clicked_topic = None
        for i, topic in enumerate(topics):
            with cols[i % 3]:
                if st.button(f"📌 {topic}", key=f"ed_{i}", use_container_width=True):
                    _clicked_topic = topic

        # editorial content columns ke BAHAR, full-width render hota hai
        if _clicked_topic:
            st.session_state.ca_editorial_topic = _clicked_topic
            st.session_state.ca_editorial = ""
            st.divider()
            st.markdown(f"<div class='sec-label'>📝 {_clicked_topic}</div>", unsafe_allow_html=True)
            with st.container(height=700, border=True):
                result = _sstream(get_editorial(_clicked_topic))
            st.session_state.ca_editorial = result
        elif st.session_state.ca_editorial:
            st.divider()
            st.markdown(f"<div class='sec-label'>📝 {st.session_state.ca_editorial_topic}</div>", unsafe_allow_html=True)
            with st.container(height=700, border=True):
                st.markdown(st.session_state.ca_editorial)
        else:
            st.markdown("""<div class='empty-state'>
                <span class='es-icon'>📝</span>
                <div class='es-text'>Click any topic above to read editorial analysis</div>
            </div>""", unsafe_allow_html=True)

    # ── Monthly Digest — FIXED ──
    elif mode == "monthly":
        months = get_available_months()
        month_labels = [f"{m[0]} {m[1]}" for m in months]
        col1, _ = st.columns([2, 5])
        with col1:
            selected_month = st.selectbox("Month", month_labels, label_visibility="collapsed")
        st.write("")

        if st.button("🚀 Generate Monthly Digest"):
            st.session_state.ca_monthly = ""          # ← pehle clear karo
            month_name, year_name = selected_month.split(" ")
            with st.container(height=700, border=True):
                result = _sstream(get_monthly_summary(month_name, year_name))
            st.session_state.ca_monthly = result      # ← save karo

        # ← if/else ki jagah if not — duplicate nahi aayega
        elif st.session_state.ca_monthly:
            with st.container(height=700, border=True):
                st.markdown(st.session_state.ca_monthly)
        else:
            st.markdown("""<div class='empty-state'>
                <span class='es-icon'>📚</span>
                <div class='es-text'>Select a month and generate the digest</div>
            </div>""", unsafe_allow_html=True)
# =========================================================
# 📄 MY PDFs
# =========================================================

elif st.session_state.page == "upload":

    st.markdown("<div class='pg-eyebrow'>Step 6 — Advanced Material</div><div class='pg-title'>📄 PDF Study Tool</div>", unsafe_allow_html=True)

    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

    if uploaded_file is not None:
        if st.session_state.get("upload_filename") != uploaded_file.name:
            try:
                with st.spinner("Processing your PDF..."):
                    text, fname, file_hash = read_uploaded_pdf(uploaded_file)
                    notes, book_name, paper, subject_area = make_upload_notes(text, filename=fname)
                    db = make_upload_db(text, file_hash=file_hash)

                st.session_state.upload_text      = text
                st.session_state.upload_db        = db
                st.session_state.upload_notes     = notes
                st.session_state.upload_filename  = fname
                st.session_state.upload_book_name = book_name
                st.session_state.upload_paper     = paper
                st.session_state.upload_subject   = subject_area
                st.session_state.upload_chat      = []
            except Exception as e:
                st.error(f"⚠️ Could not process PDF: {str(e)}")
                st.stop()

    if "upload_db" not in st.session_state:
        st.markdown("""<div class='empty-state'>
            <span class='es-icon'>📄</span>
            <div class='es-text'>No PDF uploaded yet</div>
            <div class='es-sub'>Upload Laxmikanth, Spectrum, Vision notes — any study material</div>
        </div>""", unsafe_allow_html=True)
    else:
        book_name = st.session_state.get("upload_book_name", "")
        paper     = st.session_state.get("upload_paper", "")
        subject   = st.session_state.get("upload_subject", "")

        st.markdown(f"""
        <div style='background:#eef1fd;border:1.5px solid #c7d0f8;border-radius:12px;
        padding:12px 18px;margin-bottom:16px;display:flex;gap:24px;flex-wrap:wrap;'>
            <span style='font-size:12px;color:#4361ee;font-weight:700;'>📄 {book_name}</span>
            <span style='font-size:12px;color:#7c3aed;font-weight:600;'>📋 {paper}</span>
            <span style='font-size:12px;color:#6b7490;'>🔖 {subject}</span>
        </div>
        """, unsafe_allow_html=True)

        st.divider()
        st.markdown("<div class='sec-label'>📋 AI Notes</div>", unsafe_allow_html=True)
        with st.container(height=500, border=True):
            st.markdown(st.session_state.upload_notes)

        st.divider()
        st.markdown("<div class='sec-label'>💬 Ask from this Document</div>", unsafe_allow_html=True)

        for m in st.session_state.upload_chat:
            with st.chat_message(m["role"]):
                st.markdown(m["content"])

        if q := st.chat_input("Ask anything from your uploaded material..."):
            st.session_state.upload_chat.append({"role": "user", "content": q})
            with st.chat_message("user"): st.markdown(q)
            with st.chat_message("assistant"):
                ans = _sstream(ask_upload(
                    q,
                    st.session_state.upload_db,
                    book_name=st.session_state.get("upload_book_name", ""),
                    paper=st.session_state.get("upload_paper", ""),
                    chat_history=st.session_state.upload_chat[:-1],
                ))
            st.session_state.upload_chat.append({"role": "assistant", "content": ans})
            st.session_state.upload_conv_id = save_exchange("upload", q, ans, st.session_state.get("upload_conv_id"), title=q[:50])


# =========================================================
# ✍️ EVALUATOR
# =========================================================

elif st.session_state.page == "eval":

    st.markdown("<div class='pg-eyebrow'>Step 8 — Test Yourself</div><div class='pg-title'>✍️ Answer Evaluator</div>", unsafe_allow_html=True)

    q = st.text_area("Question", height=110, placeholder="Paste the UPSC question here...")
    a = st.text_area("Your Answer", height=300, placeholder="Write your answer here...")

    st.write("")
    if st.button("📊  Evaluate My Answer"):
        st.divider()
        st.markdown("<div class='sec-label'>���� Evaluation Report</div>", unsafe_allow_html=True)
        with st.container(height=600, border=True):
            _sstream(evaluate_answer(q, a))


# =========================================================
# 📝 PYQ PRACTICE
# =========================================================

elif st.session_state.page == "pyq":

    st.markdown("<div class='pg-eyebrow'>Step 7 — Practice</div><div class='pg-title'>📝 PYQ Practice</div>", unsafe_allow_html=True)

    for k, v in [
        ("pyq_mode", "ai"),
        ("pyq_type", "Prelims"),
        ("pyq_questions", []),
        ("pyq_idx", 0),
        ("pyq_selected_opt", None),
        ("pyq_revealed", False),
        ("pyq_hint_shown", False),
        ("pyq_score", {"correct": 0, "wrong": 0, "total": 0}),
        ("pyq_custom_parsed", None),
        ("pyq_custom_text", ""),
        ("paste_mains_timer", None),
    ]:
        if k not in st.session_state:
            st.session_state[k] = v

    m1, m2, m3, m4, _ = st.columns([1.7, 1.7, 1.5, 1.6, 2.5])
    with m1:
        if st.button("🤖 AI Practice Questions", use_container_width=True):
            st.session_state.pyq_mode = "ai"
            st.session_state.pyq_questions = []
            st.session_state.pyq_idx = 0
            st.session_state.pyq_revealed = False
            st.session_state.pyq_selected_opt = None
    with m2:
        if st.button("✏️ Paste Your Question", use_container_width=True):
            st.session_state.pyq_mode = "paste"
            st.session_state.pyq_custom_parsed = None
    with m3:
        if st.button("📚 My PYQ Bank", use_container_width=True):
            st.session_state.pyq_mode = "bank"
            st.session_state.pyq_questions = []
            st.session_state.pyq_idx = 0
            st.session_state.pyq_revealed = False
            st.session_state.pyq_selected_opt = None
    with m4:
        if st.button("🎥 From Lecture", use_container_width=True):
            st.session_state.pyq_mode = "lecture"
            st.session_state.pyq_questions = []
            st.session_state.pyq_idx = 0
            st.session_state.pyq_revealed = False
            st.session_state.pyq_selected_opt = None

    st.divider()

    # ══════════════════════════════════════
    # AI MODE
    # ══════════════════════════════════════
    if st.session_state.pyq_mode == "ai":

        st.markdown("""
        <div style='background:#fff8e6;border:1.5px solid #fcd34d;border-radius:12px;
        padding:10px 16px;margin-bottom:20px;display:flex;align-items:center;gap:10px;'>
            <span>🤖</span>
            <span style='font-size:12px;color:#92400e;font-weight:600;'>
            AI Practice Questions — Not actual UPSC PYQs. Verify facts before treating as authoritative.</span>
        </div>
        """, unsafe_allow_html=True)

        fc1, fc2, fc3, fc4, fc5 = st.columns([1.2, 1.2, 1.5, 1.2, 1])
        with fc1: q_type     = st.selectbox("Type",       ["Prelims MCQ", "Mains 10-mark", "Mains 15-mark"])
        with fc2: paper      = st.selectbox("GS Paper",   ["GS1", "GS2", "GS3", "GS4"])
        with fc3:
            subjects = get_subjects_for_paper(paper)
            subject  = st.selectbox("Subject", subjects)
            if subject == "Any Subject":
                subject = "General Studies"
        with fc4: difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)
        with fc5: count      = st.selectbox("Count",      [3, 5, 7, 10], index=1)

        st.write("")
        if st.button("⚡ Generate Questions"):
            q_type_val = "Prelims" if "Prelims" in q_type else "Mains"
            marks_val  = 15 if "15" in q_type else 10
            with st.spinner(f"Generating {count} questions on {subject}..."):
                qs = generate_ai_questions(
                    paper=paper, subject=subject, q_type=q_type_val,
                    marks=marks_val, count=count, difficulty=difficulty,
                )
            if not qs:
                st.error("⚠️ Question generation failed. Please try again.")
            else:
                st.session_state.pyq_questions    = qs
                st.session_state.pyq_idx          = 0
                st.session_state.pyq_type         = q_type_val
                st.session_state.pyq_revealed     = False
                st.session_state.pyq_selected_opt = None
                st.session_state.pyq_hint_shown   = False
                st.session_state.pyq_score        = {"correct": 0, "wrong": 0, "total": 0}
                st.rerun()

        st.divider()

        qs = st.session_state.pyq_questions
        if not qs:
            st.markdown("""<div class='empty-state'>
                <span class='es-icon'>🤖</span>
                <div class='es-text'>Select filters and generate questions</div>
            </div>""", unsafe_allow_html=True)
        else:
            _render_question_session(qs)

    # ══════════════════════════════════════
    # PASTE MODE
    # ══════════════════════════════════════
    # ══════════════════════════════════════
    # MY PYQ BANK MODE  (grounded on the user's own uploaded papers)
    # ══════════════════════════════════════
    elif st.session_state.pyq_mode == "bank":

        st.markdown("""
        <div style='background:#eef7ee;border:1.5px solid #a7d7a7;border-radius:12px;
        padding:10px 16px;margin-bottom:18px;display:flex;align-items:center;gap:10px;'>
            <span>📚</span>
            <span style='font-size:12px;color:#256029;font-weight:600;'>
            Upload your own previous-year papers — AI builds practice questions grounded on YOUR papers (inspired, not exact originals). Verify facts before treating as authoritative.</span>
        </div>
        """, unsafe_allow_html=True)

        has_bank = pyq_bank_status()

        up1, up2 = st.columns([3, 1.4])
        with up1:
            bank_pdf = st.file_uploader("Upload a previous-year question paper (PDF)",
                                        type=["pdf"], key="bank_pdf")
        with up2:
            st.write("")
            st.write("")
            if st.button("➕ Add to my bank", use_container_width=True,
                         disabled=(bank_pdf is None)):
                with st.spinner("Reading & saving your paper..."):
                    try:
                        res = upload_pyq_bank(bank_pdf)
                        st.success(f"Added ✓ ~{res.get('approx_questions','?')} questions "
                                   f"detected from {res.get('filename','your PDF')}.")
                    except Exception:
                        st.error("⚠️ Upload failed. Make sure it's a text PDF (not a scanned image).")
                st.rerun()

        if has_bank:
            st.caption("✅ Your bank is ready — generate grounded practice questions below.")
        else:
            st.caption("📭 No paper uploaded yet — upload a PDF to build your personal bank.")

        st.write("")
        fc1, fc2, fc3, fc4, fc5 = st.columns([1.2, 1.2, 1.5, 1.2, 1])
        with fc1: q_type     = st.selectbox("Type",       ["Prelims MCQ", "Mains 10-mark", "Mains 15-mark"], key="bank_type")
        with fc2: paper      = st.selectbox("GS Paper",   ["GS1", "GS2", "GS3", "GS4"], key="bank_paper")
        with fc3:
            subjects = get_subjects_for_paper(paper)
            subject  = st.selectbox("Subject", subjects, key="bank_subject")
            if subject == "Any Subject":
                subject = "General Studies"
        with fc4: difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1, key="bank_diff")
        with fc5: count      = st.selectbox("Count",      [3, 5, 7, 10], index=1, key="bank_count")

        st.write("")
        if st.button("⚡ Generate from my bank", disabled=(not has_bank)):
            q_type_val = "Prelims" if "Prelims" in q_type else "Mains"
            marks_val  = 15 if "15" in q_type else 10
            with st.spinner("Generating grounded questions from your bank..."):
                result = generate_bank_questions(
                    paper=paper, subject=subject, q_type=q_type_val,
                    marks=marks_val, count=count, difficulty=difficulty,
                )
            qs = result.get("questions", [])
            if not qs:
                st.warning(result.get("notice") or "Couldn't generate questions. Try a different topic or upload more papers.")
            else:
                st.session_state.pyq_questions    = qs
                st.session_state.pyq_idx          = 0
                st.session_state.pyq_type         = q_type_val
                st.session_state.pyq_revealed     = False
                st.session_state.pyq_selected_opt = None
                st.session_state.pyq_hint_shown   = False
                st.session_state.pyq_score        = {"correct": 0, "wrong": 0, "total": 0}
                st.rerun()

        st.divider()

        qs = st.session_state.pyq_questions
        if not qs:
            st.markdown("""<div class='empty-state'>
                <span class='es-icon'>📚</span>
                <div class='es-text'>Upload your PYQ PDF and generate grounded questions</div>
            </div>""", unsafe_allow_html=True)
        else:
            _render_question_session(qs)

        st.write("")
        if has_bank:
            if st.button("🗑️ Clear my bank"):
                clear_pyq_bank()
                st.session_state.pyq_questions = []
                st.rerun()

    # ══════════════════════════════════════
    # FROM LECTURE MODE  (grounded on a processed YouTube lecture)
    # ══════════════════════════════════════
    elif st.session_state.pyq_mode == "lecture":

        st.markdown("""
        <div style='background:#eef1fd;border:1.5px solid #c7d0f8;border-radius:12px;
        padding:10px 16px;margin-bottom:18px;display:flex;align-items:center;gap:10px;'>
            <span>🎥</span>
            <span style='font-size:12px;color:#3730a3;font-weight:600;'>
            Practice on a lecture you studied — questions come straight from that video's content. Process the lecture in the Lecture section first. Verify facts before treating as authoritative.</span>
        </div>
        """, unsafe_allow_html=True)

        lec_url = st.text_input("YouTube lecture URL", key="lec_q_url",
                                placeholder="Paste the YouTube lecture you studied...")

        fc1, fc2, fc3, fc4, fc5 = st.columns([1.2, 1.2, 1.5, 1.2, 1])
        with fc1: q_type     = st.selectbox("Type",       ["Prelims MCQ", "Mains 10-mark", "Mains 15-mark"], key="lec_type")
        with fc2: paper      = st.selectbox("GS Paper",   ["GS1", "GS2", "GS3", "GS4"], key="lec_paper")
        with fc3:
            subjects = get_subjects_for_paper(paper)
            subject  = st.selectbox("Subject (optional focus)", subjects, key="lec_subject")
            if subject == "Any Subject":
                subject = "General Studies"
        with fc4: difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1, key="lec_diff")
        with fc5: count      = st.selectbox("Count",      [3, 5, 7, 10], index=1, key="lec_count")

        st.caption("Tip: process the lecture in the Lecture section first — then the questions come straight from that video.")
        st.write("")
        if st.button("⚡ Generate from lecture", disabled=(not (lec_url and lec_url.strip()))):
            q_type_val = "Prelims" if "Prelims" in q_type else "Mains"
            marks_val  = 15 if "15" in q_type else 10
            with st.spinner("Generating questions from the lecture..."):
                result = generate_lecture_questions(
                    lec_url.strip(), paper=paper, subject=subject, q_type=q_type_val,
                    marks=marks_val, count=count, difficulty=difficulty,
                )
            qs = result.get("questions", [])
            if not qs:
                st.warning(result.get("notice") or "Couldn't generate from this lecture. Make sure it's processed and has a transcript.")
            else:
                st.session_state.pyq_questions    = qs
                st.session_state.pyq_idx          = 0
                st.session_state.pyq_type         = q_type_val
                st.session_state.pyq_revealed     = False
                st.session_state.pyq_selected_opt = None
                st.session_state.pyq_hint_shown   = False
                st.session_state.pyq_score        = {"correct": 0, "wrong": 0, "total": 0}
                st.rerun()

        st.divider()

        qs = st.session_state.pyq_questions
        if not qs:
            st.markdown("""<div class='empty-state'>
                <span class='es-icon'>🎥</span>
                <div class='es-text'>Paste a YouTube lecture and generate grounded questions</div>
            </div>""", unsafe_allow_html=True)
        else:
            _render_question_session(qs)

    # ══════════════════════════════════════
    # PASTE MODE
    # ══════════════════════════════════════
    else:
        st.markdown("""
        <div style='font-size:13px;color:#6b7490;margin-bottom:16px;line-height:1.7;'>
        Paste any question — UPSC PYQ, coaching test, or your own.<br>
        <strong>Prelims:</strong> include options (a)(b)(c)(d) — AI auto-detects.<br>
        <strong>Mains:</strong> just paste the question — AI evaluates your answer.
        </div>
        """, unsafe_allow_html=True)

        custom_q = st.text_area("Paste question here", height=200, key="paste_q_input",
            placeholder="Paste Prelims MCQ with options or Mains question here...")

        if custom_q and custom_q.strip():
            if st.button("🔍 Parse & Start Practice"):
                with st.spinner("Reading your question..."):
                    parsed = parse_pasted_question(custom_q.strip())
                st.session_state.pyq_custom_parsed  = parsed
                st.session_state.pyq_custom_text    = custom_q.strip()
                st.session_state.pyq_revealed       = False
                st.session_state.pyq_selected_opt   = None
                st.session_state.pyq_hint_shown     = False
                st.session_state.paste_mains_timer  = None
                st.rerun()

        if st.session_state.pyq_custom_parsed:
            parsed = st.session_state.pyq_custom_parsed
            q_text = st.session_state.pyq_custom_text

            year_str = str(parsed.get("year", "")) if parsed.get("year", 0) else "Year not detected"
            st.markdown(f"""
            <div style='background:#eef1fd;border:1.5px solid #c7d0f8;border-radius:12px;
            padding:10px 18px;margin:14px 0;display:flex;gap:20px;flex-wrap:wrap;align-items:center;'>
                <span style='font-size:12px;color:#4361ee;font-weight:800;'>
                    {"📊 Prelims MCQ" if parsed["type"]=="prelims" else "✍️ Mains " + str(parsed.get("marks",10)) + " marks"}</span>
                <span style='font-size:12px;color:#7c3aed;font-weight:700;'>📋 {parsed.get("paper","GS1")}</span>
                <span style='font-size:12px;color:#6b7490;'>🔖 {parsed.get("subject","General Studies")}</span>
                <span style='font-size:12px;color:#9099c0;'>📅 {year_str}</span>
            </div>
            """, unsafe_allow_html=True)

            st.divider()

            # ── Prelims paste ──
            if parsed["type"] == "prelims":
                options  = parsed.get("options", [])
                revealed = st.session_state.pyq_revealed
                sel      = st.session_state.pyq_selected_opt

                st.markdown(f"""
                <div style='background:white;border:1.5px solid #e8ecf8;border-radius:16px;
                padding:24px 28px;margin-bottom:20px;border-top:3px solid #4361ee;
                box-shadow:0 2px 12px rgba(15,18,37,.06);'>
                    <div style='font-size:15px;font-weight:600;color:#1e2235;line-height:1.9;
                    white-space:pre-line;'>{parsed.get("question", q_text)}</div>
                </div>
                """, unsafe_allow_html=True)

                if options and len(options) >= 2:
                    if not revealed:
                        for i, opt in enumerate(options):
                            if st.button(f"{chr(65+i)}.  {opt}", key=f"paste_opt_{i}", use_container_width=True):
                                st.session_state.pyq_selected_opt = i
                                st.rerun()

                        if sel is not None:
                            st.markdown(f"""
                            <div style='background:#eef1fd;border:2px solid #4361ee;border-radius:10px;
                            padding:10px 16px;font-size:13px;color:#4361ee;font-weight:700;margin:8px 0;'>
                                ✓ Selected: {chr(65+sel)}. {options[sel]}
                            </div>
                            """, unsafe_allow_html=True)

                        st.write("")
                        ca1, ca2, _ = st.columns([1.5, 1.5, 5])
                        with ca1:
                            if st.button("✅ I got it Right", use_container_width=True,
                                         disabled=sel is None, key="paste_correct"):
                                st.session_state.pyq_revealed = True
                                st.session_state.pyq_score["correct"] += 1
                                st.session_state.pyq_score["total"] += 1
                                st.rerun()
                        with ca2:
                            if st.button("❌ I got it Wrong", use_container_width=True,
                                         disabled=sel is None, key="paste_wrong"):
                                st.session_state.pyq_revealed = True
                                st.session_state.pyq_score["wrong"] += 1
                                st.session_state.pyq_score["total"] += 1
                                st.rerun()
                    else:
                        correct_ans_input = st.text_input(
                            "Correct answer? (paste for AI explanation)",
                            placeholder="e.g. (b) 2 only",
                        )
                        selected_text = options[sel] if sel is not None and sel < len(options) else "Not selected"

                        if correct_ans_input and correct_ans_input.strip():
                            if not st.session_state.pyq_hint_shown:
                                if st.button("🤖 Get AI Explanation"):
                                    st.session_state.pyq_hint_shown = True
                                    st.rerun()
                            if st.session_state.pyq_hint_shown:
                                st.markdown("**🤖 AI Explanation:**")
                                _sstream(get_prelims_hint(
                                    question=parsed.get("question", q_text),
                                    correct_answer=correct_ans_input.strip(),
                                    student_answer=selected_text,
                                ))

                        st.write("")
                        if st.button("🔄 Try Another Question"):
                            st.session_state.pyq_custom_parsed = None
                            st.session_state.pyq_revealed      = False
                            st.session_state.pyq_selected_opt  = None
                            st.session_state.pyq_hint_shown    = False
                            st.rerun()
                else:
                    st.info("Options not detected. Enter answers manually.")
                    user_ans    = st.text_input("Your answer", placeholder="Type your answer...")
                    correct_ans = st.text_input("Correct answer", placeholder="Paste correct answer...")
                    if user_ans and correct_ans:
                        if st.button("💡 Explain"):
                            _sstream(get_prelims_hint(
                                question=parsed.get("question", q_text),
                                correct_answer=correct_ans,
                                student_answer=user_ans,
                            ))

            # ── Mains paste ──
            else:
                marks      = parsed.get("marks", 10)
                word_limit = 250 if marks == 15 else 150
                time_min   = 12 if marks == 15 else 7
                p_question = parsed.get("question", q_text)

                st.markdown(f"""
                <div style='background:white;border:1.5px solid #e8ecf8;border-radius:16px;
                padding:24px 28px;margin-bottom:16px;border-top:3px solid #7c3aed;
                box-shadow:0 2px 12px rgba(15,18,37,.06);'>
                    <div style='font-size:15px;font-weight:600;color:#1e2235;line-height:1.9;'>{p_question}</div>
                </div>
                """, unsafe_allow_html=True)

                mains_answer_block(
                    component_key="paste_mains",
                    word_limit=word_limit,
                    time_minutes=time_min,
                    marks=marks,
                    placeholder=f"Write your {word_limit}-word answer here...",
                    question=p_question,
                    keywords=[],
                    evaluate_fn=evaluate_mains,
                )