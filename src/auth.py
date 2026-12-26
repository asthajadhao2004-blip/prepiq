import hashlib
import hmac
import json
import os
import re
import secrets

import streamlit as st

from src.theme import apply_theme

USERS_FILE = "data/users.json"
USER_DIR = "data/users"
NAME_RE = re.compile(r"^[a-z0-9_]{3,20}$")


def _load():
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def _save(users):
    os.makedirs("data", exist_ok=True)
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f)


def _hash(password, salt_hex):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                               bytes.fromhex(salt_hex), 200_000).hex()


def clean(username):
    return username.strip().lower()


def user_file(username):
    os.makedirs(USER_DIR, exist_ok=True)
    return os.path.join(USER_DIR, f"{username}.json")


def signup(username, password, display):
    u = clean(username)
    if not NAME_RE.match(u):
        return False, "Username must be 3-20 characters: letters, numbers or underscore."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    users = _load()
    if u in users:
        return False, "That username is taken. Pick another one."
    salt = secrets.token_hex(16)
    users[u] = {"salt": salt, "hash": _hash(password, salt),
                "name": display.strip() or u}
    _save(users)
    return True, u


def check_login(username, password):
    u = clean(username)
    rec = _load().get(u)
    if not rec or not hmac.compare_digest(rec["hash"], _hash(password, rec["salt"])):
        return False, "Wrong username or password."
    return True, u


def display_name(username):
    return _load().get(username, {}).get("name", username)


def _enter(username):
    ss = st.session_state
    ss.username = username
    ss.display_name = display_name(username)
    ss.entered = True
    st.rerun()


def logout():
    st.session_state.clear()


def require_login():
    """Shows the login screen and stops the app until someone is signed in."""
    if st.session_state.get("username"):
        return
    apply_theme()
    st.markdown("<h1 style='text-align:center'>🎯 PrepIQ</h1>"
                "<p style='text-align:center;color:#a9a3d6'>Log in to keep your own progress</p>",
                unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1.6, 1])
    with mid:
        t1, t2 = st.tabs(["Log in", "Sign up"])
        with t1:
            with st.form("login_form"):
                u = st.text_input("Username")
                p = st.text_input("Password", type="password")
                go = st.form_submit_button("Log in", type="primary")
            if go:
                ok, res = check_login(u, p)
                if ok:
                    _enter(res)
                else:
                    st.error(res)
        with t2:
            with st.form("signup_form"):
                n = st.text_input("Your name (shown on the dashboard)")
                u2 = st.text_input("Choose a username")
                p2 = st.text_input("Choose a password", type="password")
                go2 = st.form_submit_button("Create account", type="primary")
            if go2:
                ok, res = signup(u2, p2, n)
                if ok:
                    _enter(res)
                else:
                    st.error(res)
            st.caption("Use a password you don't use anywhere else. This is a student demo login.")
    st.stop()