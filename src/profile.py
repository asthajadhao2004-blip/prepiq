import json
import os
from datetime import date, timedelta

import streamlit as st

from src.auth import user_file


def public_mode():
    try:
        return bool(st.secrets.get("PUBLIC_MODE", False))
    except Exception:
        return False


def profile_path():
    return user_file(st.session_state.get("username", "guest"))


def _today():
    return date.today().isoformat()


def load_profile():
    ss = st.session_state
    if "history" in ss:
        return
    p = {}
    path = profile_path()
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                p = json.load(f)
        except Exception:
            p = {}
    ss.history = p.get("history", [])
    ss.user_name = p.get("name") or ss.get("display_name", "Student")
    ss.days = p.get("days", [])
    ss.saved_n = p.get("saved_n", len(ss.history))
    if p.get("day") == _today():
        ss.day = p["day"]
        ss.day_start = p.get("day_start", 0)
    else:
        ss.day = _today()
        ss.day_start = len(ss.history)


def save_profile():
    ss = st.session_state
    if not ss.get("username") or "history" not in ss:
        return
    n = len(ss.history)
    if n > ss.saved_n and _today() not in ss.days:
        ss.days.append(_today())
    ss.saved_n = n
    with open(profile_path(), "w", encoding="utf-8") as f:
        json.dump({"history": ss.history, "name": ss.user_name, "days": ss.days,
                   "saved_n": ss.saved_n, "day": ss.day, "day_start": ss.day_start},
                  f, default=str)


def streak(days):
    s = set(days)
    d = date.today()
    if d.isoformat() not in s:
        d -= timedelta(days=1)
    c = 0
    while d.isoformat() in s:
        c += 1
        d -= timedelta(days=1)
    return c


def stats():
    ss = st.session_state
    h = ss.history
    n = len(h)
    acc = round(100 * sum(x["score"] for x in h) / (5 * n)) if n else 0
    points = int(sum(round(x["score"] * 10) for x in h))
    return {"done": n, "acc": acc, "points": points, "streak": streak(ss.days)}


def today_count():
    ss = st.session_state
    return max(0, len(ss.history) - ss.day_start)