"""auth_gate.py - Streamlit frontend ka login/register gate.

Frontend ko FastAPI backend ke /auth/login & /auth/register se authenticate karta
hai (JWT). Token st.session_state mein store hota hai. require_login() ko app.py
ke top par (CSS ke baad) call karo - login na hone par poori app gate ho jaati hai.

Backend URL .env / environment se aata hai (default localhost:8000).
api_headers() har backend call mein bhejna (Authorization: Bearer <token>).
"""
import os

import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
API_PREFIX = os.getenv("API_PREFIX", "/api/v1")
LOGIN_URL = f"{BACKEND_URL}{API_PREFIX}/auth/login"
REGISTER_URL = f"{BACKEND_URL}{API_PREFIX}/auth/register"
FORGOT_URL = f"{BACKEND_URL}{API_PREFIX}/auth/forgot-password"
RESET_URL = f"{BACKEND_URL}{API_PREFIX}/auth/reset-password"

_CONN_ERR = (
    "⚠️ Couldn't connect to the server. Is the backend running?\n"
    "(uv run uvicorn src.api.main:app --reload)"
)


def is_authenticated() -> bool:
    return bool(st.session_state.get("access_token"))


def api_headers() -> dict:
    """Har backend API call mein ye headers bhejna."""
    token = st.session_state.get("access_token", "")
    return {"Authorization": f"Bearer {token}"} if token else {}


def _store_session(token: str, email: str):
    st.session_state["access_token"] = token
    st.session_state["user_email"] = email


def _attempt_login(email: str, password: str):
    """Returns (success: bool, error_message: str)."""
    try:
        resp = requests.post(
            LOGIN_URL,
            data={"username": email, "password": password},  # OAuth2 form
            timeout=15,
        )
    except requests.exceptions.RequestException:
        return False, _CONN_ERR

    if resp.status_code == 200:
        _store_session(resp.json().get("access_token", ""), email)
        return True, ""
    if resp.status_code == 401:
        return False, "❌ Incorrect email or password."
    if resp.status_code == 429:
        return False, "⏳ Too many attempts. Please try again shortly."
    return False, f"⚠️ Login failed (status {resp.status_code})."


def _attempt_register(email: str, password: str, name: str):
    """Naya account banao (auto-login). Returns (success, error_message)."""
    try:
        resp = requests.post(
            REGISTER_URL,
            json={"email": email, "password": password, "name": name},
            timeout=15,
        )
    except requests.exceptions.RequestException:
        return False, _CONN_ERR

    if resp.status_code in (200, 201):
        _store_session(resp.json().get("access_token", ""), email)
        return True, ""
    if resp.status_code == 400:
        try:
            detail = resp.json().get("detail", "")
        except Exception:
            detail = ""
        return False, f"❌ {detail or 'Registration failed.'}"
    if resp.status_code == 422:
        return False, "❌ Please enter a valid email and password."
    if resp.status_code == 429:
        return False, "⏳ Too many attempts. Please try again shortly."
    return False, f"⚠️ Register failed (status {resp.status_code})."


def render_logout():
    """Topbar mein clean logout button."""
    if not is_authenticated():
        return
    if st.button("🚪 Logout", key="logout_btn", use_container_width=True):
        for k in ("access_token", "user_email"):
            st.session_state.pop(k, None)
        # history-related session state bhi clear karo (next user ke liye)
        for k in list(st.session_state.keys()):
            if str(k).startswith(("conv_", "history_", "chat_")):
                st.session_state.pop(k, None)
        st.rerun()


def _attempt_forgot(email: str):
    """Request a password-reset link. Returns (ok, message)."""
    try:
        resp = requests.post(FORGOT_URL, json={"email": email}, timeout=15)
    except requests.exceptions.RequestException:
        return False, _CONN_ERR
    if resp.status_code == 200:
        return True, resp.json().get(
            "message", "If an account exists for that email, a reset link has been sent."
        )
    if resp.status_code == 429:
        return False, "⏳ Too many attempts. Please try again shortly."
    return False, "⚠️ Something went wrong. Please try again."


def _attempt_reset(token: str, new_password: str):
    """Submit a new password using a reset token. Returns (ok, message)."""
    try:
        resp = requests.post(
            RESET_URL, json={"token": token, "new_password": new_password}, timeout=15
        )
    except requests.exceptions.RequestException:
        return False, _CONN_ERR
    if resp.status_code == 200:
        return True, resp.json().get("message", "Password updated. Please sign in.")
    try:
        detail = resp.json().get("detail", "")
    except Exception:
        detail = ""
    return False, f"❌ {detail or 'Invalid or expired reset link.'}"


def _render_reset(token: str):
    """Render the reset-password form reached via the emailed link."""
    _auth_header()
    _, mid, _ = st.columns([1, 1.4, 1])
    with mid:
        st.markdown("#### Set a new password")
        with st.form("reset_form", clear_on_submit=False):
            new_pw = st.text_input(
                "New password", type="password",
                placeholder="At least 6 characters", key="reset_pw",
            )
            new_pw2 = st.text_input(
                "Confirm new password", type="password",
                placeholder="Re-enter password", key="reset_pw2",
            )
            submitted = st.form_submit_button("Update password", use_container_width=True)
        if submitted:
            if not new_pw or len(new_pw) < 6:
                st.warning("Password must be at least 6 characters.")
            elif new_pw != new_pw2:
                st.warning("Passwords do not match.")
            else:
                with st.spinner("Updating password..."):
                    ok, msg = _attempt_reset(token, new_pw)
                if ok:
                    st.session_state["_reset_ok"] = msg + " Please sign in with your new password."
                    st.query_params.clear()
                    st.rerun()
                else:
                    st.error(msg)
    st.stop()


def _auth_header():
    st.markdown(
        """
        <style>
          /* Streamlit ka 'Press Enter to submit form' hint hide karo (eye-icon overlap fix) */
          div[data-testid="InputInstructions"] { display: none !important; }
        </style>
        <div style='max-width:420px;margin:6vh auto 0 auto;text-align:center;'>
            <div style='width:64px;height:64px;margin:0 auto 18px auto;
                background:linear-gradient(135deg,#4361ee,#7c3aed);border-radius:18px;
                display:flex;align-items:center;justify-content:center;font-size:32px;
                box-shadow:0 8px 28px rgba(67,97,238,0.3);'>🧠</div>
            <div style='font-family:"Sora",sans-serif;font-size:28px;font-weight:800;
                color:#0f1225;letter-spacing:-0.8px;'>UPSC<span style='color:#4361ee;'>AI</span></div>
            <div style='color:#6b7490;font-size:14px;margin-top:6px;'>Sign in or create your account</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def require_login():
    """Logged-in nahi hai to styled login/register screen dikhakar app rok do."""
    if is_authenticated():
        return

    # Password reset flow: user landed via emailed link (?reset_token=...)
    _reset_token = st.query_params.get("reset_token")
    if _reset_token:
        _render_reset(_reset_token)
        return

    _auth_header()

    _reset_ok = st.session_state.pop("_reset_ok", None)
    if _reset_ok:
        _, _okcol, _ = st.columns([1, 1.4, 1])
        with _okcol:
            st.success(_reset_ok)

    _, mid, _ = st.columns([1, 1.4, 1])
    with mid:
        login_tab, register_tab = st.tabs(["🔓  Sign In", "✨  Create Account"])

        # ---- LOGIN ----
        with login_tab:
            with st.form("login_form", clear_on_submit=False):
                email = st.text_input("Email", placeholder="you@example.com", key="login_email")
                password = st.text_input(
                    "Password", type="password", placeholder="••••••••", key="login_pw"
                )
                submitted = st.form_submit_button("🔓  Sign In", use_container_width=True)
            if submitted:
                if not email or not password:
                    st.warning("Please enter both email and password.")
                else:
                    with st.spinner("Signing in..."):
                        ok, msg = _attempt_login(email.strip(), password)
                    if ok:
                        st.rerun()
                    else:
                        st.error(msg)

            with st.expander("Forgot your password?"):
                with st.form("forgot_form", clear_on_submit=False):
                    fp_email = st.text_input(
                        "Account email", placeholder="you@example.com", key="forgot_email"
                    )
                    fp_sub = st.form_submit_button("Send reset link", use_container_width=True)
                if fp_sub:
                    if not fp_email:
                        st.warning("Please enter your account email.")
                    else:
                        with st.spinner("Sending reset link..."):
                            ok, msg = _attempt_forgot(fp_email.strip())
                        if ok:
                            st.success(msg)
                        else:
                            st.error(msg)

        # ---- REGISTER ----
        with register_tab:
            with st.form("register_form", clear_on_submit=False):
                r_name = st.text_input("Name", placeholder="Your name", key="reg_name")
                r_email = st.text_input("Email", placeholder="you@example.com", key="reg_email")
                r_pw = st.text_input(
                    "Password", type="password", placeholder="At least 6 characters", key="reg_pw"
                )
                r_pw2 = st.text_input(
                    "Confirm Password", type="password", placeholder="Re-enter password", key="reg_pw2"
                )
                r_submitted = st.form_submit_button("✨  Create Account", use_container_width=True)
            if r_submitted:
                if not r_email or not r_pw:
                    st.warning("Email and password are required.")
                elif len(r_pw) < 6:
                    st.warning("Password must be at least 6 characters.")
                elif r_pw != r_pw2:
                    st.warning("Passwords do not match.")
                else:
                    with st.spinner("Creating account..."):
                        ok, msg = _attempt_register(r_email.strip(), r_pw, r_name.strip())
                    if ok:
                        st.success("Account created! 🎉")
                        st.rerun()
                    else:
                        st.error(msg)

    st.stop()
