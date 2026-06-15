"""history_client.py - per-user chat history (frontend <-> backend /history).

- save_exchange(): ek user+assistant pair ko backend pe save karta hai.
- list_conversations()/get_messages(): purani chats fetch karta hai.
- render_history_sidebar(): left sidebar me purani chats dikhata hai + click karke load.

Sab kuch fail-safe hai: agar backend down ho to chat chalti rahegi, sirf history
save/load skip ho jaayega (koi crash nahi).
"""
import os
from datetime import datetime

import requests
import streamlit as st

from auth_gate import api_headers

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
API_PREFIX = os.getenv("API_PREFIX", "/api/v1")
BASE = f"{BACKEND_URL}{API_PREFIX}/history"

# agent -> jis session_state list me uski chat rakhi hai
AGENT_STATE = {
    "mentor": "mentor_chat",
    "ncert": "ncert_chat",
    "lecture": "lec_chat",
    "upload": "upload_chat",
}
# agent -> conversation id session key
AGENT_CONV = {
    "mentor": "mentor_conv_id",
    "ncert": "ncert_conv_id",
    "lecture": "lecture_conv_id",
    "upload": "upload_conv_id",
}
AGENT_ICON = {
    "mentor": "🧠",
    "ncert": "📚",
    "lecture": "🎥",
    "upload": "📄",
    "general": "💬",
}


# ---------------------------------------------------------------------------
# Backend calls (all fail-safe)
# ---------------------------------------------------------------------------
def _save_message(role: str, content: str, agent: str,
                  conversation_id: str | None, title: str = ""):
    """POST one message. Returns conversation_id (str) or None on failure."""
    headers = api_headers()
    if not headers:
        return conversation_id
    try:
        resp = requests.post(
            f"{BASE}/messages",
            json={
                "role": role,
                "content": content,
                "agent": agent,
                "conversation_id": conversation_id,
                "title": title,
            },
            headers=headers,
            timeout=15,
        )
        if resp.status_code in (200, 201):
            return resp.json().get("conversation_id", conversation_id)
    except requests.exceptions.RequestException:
        pass
    return conversation_id


def save_exchange(agent: str, user_content: str, assistant_content: str,
                  conv_id: str | None = None, title: str = "") -> str | None:
    """Save a user message + assistant reply in the same conversation.
    Returns the conversation_id (create hua to naya, warna wahi)."""
    cid = _save_message("user", user_content, agent, conv_id, title=title)
    if cid:
        _save_message("assistant", assistant_content, agent, cid)
    return cid


def list_conversations(agent: str | None = None) -> list:
    headers = api_headers()
    if not headers:
        return []
    try:
        params = {"agent": agent} if agent else {}
        resp = requests.get(f"{BASE}/conversations", params=params,
                            headers=headers, timeout=15)
        if resp.status_code == 200:
            return resp.json().get("conversations", [])
    except requests.exceptions.RequestException:
        pass
    return []


def get_messages(conversation_id: str) -> list:
    headers = api_headers()
    if not headers:
        return []
    try:
        resp = requests.get(f"{BASE}/conversations/{conversation_id}/messages",
                            headers=headers, timeout=15)
        if resp.status_code == 200:
            return resp.json().get("messages", [])
    except requests.exceptions.RequestException:
        pass
    return []


# ---------------------------------------------------------------------------
# UI helpers
# ---------------------------------------------------------------------------
def _fmt_date(iso: str) -> str:
    if not iso:
        return ""
    try:
        dt = datetime.fromisoformat(iso)
        return dt.strftime("%d %b, %H:%M")
    except Exception:
        return iso[:16].replace("T", " ")


def _load_conversation(convo: dict):
    """Selected conversation ke messages uske agent ki chat list me daalo."""
    agent = convo.get("agent", "")
    state_key = AGENT_STATE.get(agent)
    if not state_key:
        st.toast("Is chat ko yahan load nahi kar sakte.")
        return
    msgs = get_messages(convo["id"])
    st.session_state[state_key] = [
        {"role": m["role"], "content": m["content"]} for m in msgs
    ]
    st.session_state[AGENT_CONV[agent]] = convo["id"]
    st.session_state.page = agent
    st.rerun()


def _new_chat():
    """Current page (agar chat agent hai) ki chat fresh kar do."""
    page = st.session_state.get("page", "")
    state_key = AGENT_STATE.get(page)
    if state_key:
        st.session_state[state_key] = []
        st.session_state[AGENT_CONV[page]] = None
        st.toast("Nayi chat shuru ✨")
        st.rerun()
    else:
        st.toast("Kisi chat tool (Mentor/NCERT/Lecture/PDF) par jaakar New Chat dabao.")


def render_history_sidebar():
    """Left sidebar: user ki purani chats. require_login() ke baad call karo."""
    if not api_headers():
        return
    with st.sidebar:
        st.markdown("### 💬 Your Chats")
        if st.button("➕  New Chat", use_container_width=True, key="hist_new_chat"):
            _new_chat()
        st.caption("Mentor · NCERT · Lecture · PDF chats yahan save hoti hain")
        st.divider()

        convos = list_conversations()
        if not convos:
            st.caption("No history yet. Start a chat — it will appear here.")
            return

        for c in convos:
            icon = AGENT_ICON.get(c.get("agent", ""), "💬")
            title = (c.get("title") or "Untitled").strip()
            if len(title) > 34:
                title = title[:33] + "…"
            label = f"{icon}  {title}"
            if st.button(label, key=f"hist_{c['id']}", use_container_width=True):
                _load_conversation(c)
            st.caption(f" {_fmt_date(c.get('updated_at', ''))}")

def render_history_page():
    """Main-area history page (top-nav 'History' button se khulta hai)."""
    st.markdown(
        "<div class='pg-eyebrow'>Your saved conversations</div>"
        "<div class='pg-title'>💬 Chat History</div>",
        unsafe_allow_html=True,
    )
    if not api_headers():
        st.info("Login karke apni history dekho.")
        return
    cols = st.columns([1, 4])
    with cols[0]:
        if st.button("🔄 Refresh", use_container_width=True, key="histpage_refresh"):
            st.rerun()
    convos = list_conversations()
    if not convos:
        st.info("Abhi koi chat history nahi. Mentor / NCERT / Lecture / PDF me koi "
                "sawaal pucho — yahan apne aap save hogi.")
        return
    st.caption(f"{len(convos)} conversation(s)")
    st.write("")
    for c in convos:
        agent = c.get("agent", "")
        icon = AGENT_ICON.get(agent, "💬")
        title = (c.get("title") or "Untitled").strip()
        if len(title) > 70:
            title = title[:69] + "…"
        b, meta = st.columns([5, 2])
        with b:
            if st.button(f"{icon}  {title}", key=f"histpage_{c['id']}",
                         use_container_width=True):
                _load_conversation(c)
        with meta:
            st.caption(f"{(agent or 'chat').title()} · {_fmt_date(c.get('updated_at', ''))}")
