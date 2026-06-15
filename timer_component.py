"""
timer_component.py  -  Pure Streamlit Mains Answer Block
=========================================================
NO components.html / NO iframe / NO blink animations
Word count updates every second via st_autorefresh
"""

import time as _time
import streamlit as st
from streamlit_autorefresh import st_autorefresh
# get_model_answer imported lazily inside function to avoid circular import


def mains_answer_block(
    component_key: str,
    word_limit: int = 150,
    time_minutes: int = 7,
    marks: int = 10,
    placeholder: str = "Introduction -> Body (multiple dimensions) -> Way Forward",
    question: str = "",
    keywords: list = None,
    evaluate_fn=None,
) -> str:

    if keywords is None:
        keywords = []

    # ── Session state keys ──────────────────────────────
    sk_timer  = f"_timer_{component_key}"   # None | float | "paused:<sec>"
    sk_done   = f"_wl_done_{component_key}" # word limit hit flag
    sk_eval   = f"_eval_{component_key}"    # show evaluation flag
    sk_answer = f"_ans_{component_key}"

    for k, v in [
        (sk_timer, None), (sk_done, False),
        (sk_eval, False), (sk_answer, ""),
    ]:
        if k not in st.session_state:
            st.session_state[k] = v

    time_sec = time_minutes * 60

    # ── Decode timer ────────────────────────────────────
    tval = st.session_state[sk_timer]
    if tval is None:
        t_state   = "idle"
        remaining = time_sec
    elif isinstance(tval, str) and tval.startswith("paused:"):
        t_state   = "paused"
        remaining = int(tval.split(":")[1])
    else:
        elapsed   = int(_time.time() - tval)
        remaining = max(0, time_sec - elapsed)
        t_state   = "done" if remaining == 0 else "running"

    # ── Autorefresh every second while running ──────────
    if t_state == "running":
        st_autorefresh(interval=1000, limit=None, key=f"_ar_{component_key}")

    # ── Read latest answer ───────────────────────────────
    ta_key  = f"_ta_{component_key}"
    answer  = st.session_state.get(ta_key, st.session_state[sk_answer])
    wc      = len([w for w in answer.split() if w.strip()])

    # ── Auto-stop when word limit hit ───────────────────
    if wc >= word_limit and t_state == "running" and not st.session_state[sk_done]:
        st.session_state[sk_timer] = f"paused:{remaining}"
        st.session_state[sk_done]  = True
        t_state = "paused"
        st.rerun()

    mins_r, secs_r = divmod(remaining, 60)

    # ── Colors ──────────────────────────────────────────
    if st.session_state[sk_done]:
        timer_color = "#059669"
        timer_bg    = "#ecfdf5"
        timer_bd    = "#6ee7b7"
        status_txt  = "DONE ✓"
        dot_color   = "#059669"
    elif t_state == "running":
        if remaining <= 60:
            timer_color, timer_bg, timer_bd = "#dc2626", "#fff1f1", "#fca5a5"
        elif remaining <= 120:
            timer_color, timer_bg, timer_bd = "#d97706", "#fffbeb", "#fcd34d"
        else:
            timer_color, timer_bg, timer_bd = "#059669", "#ecfdf5", "#6ee7b7"
        status_txt = "RUNNING"
        dot_color  = timer_color
    elif t_state == "paused":
        timer_color, timer_bg, timer_bd = "#d97706", "#fffbeb", "#fcd34d"
        status_txt = "PAUSED"
        dot_color  = "#d97706"
    elif t_state == "done":
        timer_color, timer_bg, timer_bd = "#dc2626", "#fff1f1", "#fca5a5"
        status_txt = "TIME UP!"
        dot_color  = "#dc2626"
    else:
        timer_color, timer_bg, timer_bd = "#9099c0", "#f7f8fd", "#e2e6f3"
        status_txt = "READY"
        dot_color  = "#d1d5db"

    # ── Word count color ─────────────────────────────────
    if wc >= word_limit:
        wc_color = "#059669"
    elif wc >= int(word_limit * 0.8):
        wc_color = "#d97706"
    else:
        wc_color = "#4361ee"

    # ═══════════════════════════════════════════════════
    # RENDER
    # ═══════════════════════════════════════════════════

    # ── Timer card ──────────────────────────────────────
    limit_badge = (
        "<span style='font-size:11px;font-weight:700;padding:4px 12px;"
        "border-radius:20px;border:1.5px solid #6ee7b7;"
        "color:#059669;background:#ecfdf5;'>✓ Limit reached!</span>"
        if wc >= word_limit else
        f"<span style='font-size:11px;font-weight:700;padding:4px 12px;"
        f"border-radius:20px;border:1.5px solid #c7d0f8;"
        f"color:#4361ee;background:#eef1fd;'>⏱ {time_minutes} min</span>"
    )

    st.markdown(f"""
<div style='display:flex;align-items:center;gap:14px;
background:{timer_bg};border:2px solid {timer_bd};
border-radius:16px;padding:13px 20px;margin-bottom:10px;
flex-wrap:wrap;box-shadow:0 2px 10px rgba(15,18,37,.06);'>
  <div style='width:10px;height:10px;border-radius:50%;
  background:{dot_color};flex-shrink:0;'></div>
  <div style='display:flex;flex-direction:column;gap:2px;'>
    <span style='font-size:9px;font-weight:800;letter-spacing:2.5px;
    text-transform:uppercase;color:{timer_color};opacity:0.7;'>{status_txt}</span>
    <span style='font-size:32px;font-weight:900;
    font-family:"Courier New",monospace;color:{timer_color};line-height:1;'>{mins_r:02d}:{secs_r:02d}</span>
  </div>
  <div style='display:flex;gap:8px;flex-wrap:wrap;margin-left:auto;align-items:center;'>
    <span style='font-size:11px;font-weight:700;padding:4px 12px;
    border-radius:20px;border:1.5px solid #fbcfe8;
    color:#db2777;background:#fdf2f8;'>⭐ {marks} marks</span>
    <span style='font-size:11px;font-weight:700;padding:4px 12px;
    border-radius:20px;border:1.5px solid #ddd6fe;
    color:#7c3aed;background:#f5f3ff;'>📝 ~{word_limit} words</span>
    {limit_badge}
  </div>
</div>
""", unsafe_allow_html=True)

    # ── Word-limit banner ────────────────────────────────
    if st.session_state[sk_done] and not st.session_state[sk_eval]:
        st.markdown(f"""
<div style='background:#ecfdf5;border:2px solid #059669;
border-radius:14px;padding:14px 20px;margin-bottom:14px;
display:flex;align-items:center;gap:14px;
box-shadow:0 4px 14px rgba(5,150,105,.1);'>
  <span style='font-size:26px;'>🎉</span>
  <div>
    <div style='font-size:13px;font-weight:800;color:#065f46;'>
      Word limit reached — Timer stopped!
    </div>
    <div style='font-size:11.5px;color:#059669;margin-top:3px;font-weight:600;'>
      {wc} words written. Click <strong>Evaluate Now</strong> for instant AI feedback.
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

    # ── Timer control buttons ────────────────────────────
    if not st.session_state[sk_done]:
        b1, b2, b3, b4, _ = st.columns([1, 1, 1, 1, 3])
        with b1:
            if st.button("▶ Start", key=f"_bs_{component_key}",
                         disabled=(t_state in ("running", "done")),
                         use_container_width=True):
                st.session_state[sk_timer] = _time.time()
                st.rerun()
        with b2:
            if st.button("⏸ Pause", key=f"_bp_{component_key}",
                         disabled=(t_state != "running"),
                         use_container_width=True):
                st.session_state[sk_timer] = f"paused:{remaining}"
                st.rerun()
        with b3:
            if st.button("▶ Resume", key=f"_br_{component_key}",
                         disabled=(t_state != "paused"),
                         use_container_width=True):
                st.session_state[sk_timer] = _time.time() - (time_sec - remaining)
                st.rerun()
        with b4:
            if st.button("↺ Reset", key=f"_brs_{component_key}",
                         use_container_width=True):
                st.session_state[sk_timer] = None
                st.session_state[sk_done]  = False
                st.session_state[sk_eval]  = False
                st.rerun()
    else:
        _, rb = st.columns([5, 1])
        with rb:
            if st.button("↺ Reset", key=f"_brs_{component_key}",
                         use_container_width=True):
                st.session_state[sk_timer] = None
                st.session_state[sk_done]  = False
                st.session_state[sk_eval]  = False
                st.rerun()

    # ── Answer textarea ──────────────────────────────────
    answer = st.text_area(
        "Your Answer",
        value=st.session_state[sk_answer],
        height=300,
        key=ta_key,
        placeholder=placeholder,
        label_visibility="collapsed",
    )
    # Sync to persistent state
    st.session_state[sk_answer] = answer

    # ── Evaluate button ──────────────────────────────────
    st.write("")

    if evaluate_fn is not None and not st.session_state[sk_eval]:
        if st.session_state[sk_done]:
            if st.button(
                f"🚀 Evaluate Now — {marks} marks",
                key=f"_eval_cta_{component_key}",
                type="primary",
                use_container_width=False,
            ):
                if t_state == "running":
                    st.session_state[sk_timer] = f"paused:{remaining}"
                st.session_state[sk_eval] = True
                st.rerun()
        else:
            if st.button(
                f"📊 Evaluate My Answer ({marks} marks)",
                key=f"_eval_cta_{component_key}",
                use_container_width=False,
            ):
                if t_state == "running":
                    st.session_state[sk_timer] = f"paused:{remaining}"
                st.session_state[sk_eval] = True
                st.rerun()

    # ── Streaming evaluation ─────────────────────────────
    sk_model = f"_model_{component_key}"
    if sk_model not in st.session_state:
        st.session_state[sk_model] = False

    if st.session_state[sk_eval] and evaluate_fn is not None:
        if not answer or not answer.strip():
            st.warning("Please write an answer first!")
            st.session_state[sk_eval] = False
        else:
            st.divider()
            st.markdown("""
<div style='display:flex;align-items:center;gap:12px;margin-bottom:16px;'>
  <div style='width:36px;height:36px;
  background:linear-gradient(135deg,#4361ee,#7c3aed);
  border-radius:10px;display:flex;align-items:center;
  justify-content:center;font-size:18px;
  box-shadow:0 4px 12px rgba(67,97,238,.22);'>📋</div>
  <div>
    <div style='font-size:17px;font-weight:800;color:#0f1225;
    letter-spacing:-0.3px;'>AI Evaluation</div>
    <div style='font-size:11px;color:#9099c0;font-weight:600;
    letter-spacing:1px;text-transform:uppercase;'>
    Evaluating only your answer — unbiased scoring</div>
  </div>
</div>
""", unsafe_allow_html=True)

            with st.container(border=True):
                st.write_stream(evaluate_fn(
                    question=question,
                    answer=answer,
                    marks=marks,
                    keywords=keywords,
                    word_limit=word_limit,
                ))

            st.write("")

            if not st.session_state[sk_model]:
                ma1, ma2, _ = st.columns([1.4, 1.2, 3])
                with ma1:
                    if st.button("📝 Show Model Answer",
                                 key=f"_model_btn_{component_key}"):
                        st.session_state[sk_model] = True
                        st.rerun()
                with ma2:
                    if st.button("🔄 Write Another Answer",
                                 key=f"_retry_{component_key}"):
                        for k in [sk_eval, sk_done, sk_model]:
                            st.session_state[k] = False
                        st.session_state[sk_timer]  = None
                        st.session_state[sk_answer] = ""
                        if ta_key in st.session_state:
                            del st.session_state[ta_key]
                        st.rerun()
            else:
                st.markdown("""
<div style='display:flex;align-items:center;gap:10px;margin:16px 0 12px;'>
  <div style='width:32px;height:32px;background:linear-gradient(135deg,#059669,#0891b2);
  border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:16px;'>📝</div>
  <div style='font-size:15px;font-weight:800;color:#0f1225;'>Model Answer</div>
  <span style='font-size:10px;font-weight:700;padding:2px 8px;background:#ecfdf5;
  color:#059669;border:1px solid #6ee7b7;border-radius:20px;'>~{word_limit} words</span>
</div>
""".replace("{word_limit}", str(word_limit)), unsafe_allow_html=True)

                from app.agents.pyq_agent import get_model_answer
                with st.container(border=True):
                    st.write_stream(get_model_answer(
                        question=question,
                        marks=marks,
                        keywords=keywords,
                        word_limit=word_limit,
                    ))

                st.write("")
                if st.button("🔄 Write Another Answer",
                             key=f"_retry_{component_key}"):
                    for k in [sk_eval, sk_done, sk_model]:
                        st.session_state[k] = False
                    st.session_state[sk_timer]  = None
                    st.session_state[sk_answer] = ""
                    if ta_key in st.session_state:
                        del st.session_state[ta_key]
                    st.rerun()

    return answer