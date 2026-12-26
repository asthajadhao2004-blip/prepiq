import time
import pandas as pd
import streamlit as st
import plotly.express as px

from src.scorer import score_answer, missing_keywords
from src.recommender import recommend
from src.report import build_report, top_missing
from src.voice import transcribe, duration_seconds, speak, delivery_stats
from src.aptitude import load_aptitude
from src.coding_bank import PROBLEMS
from src.coding import run_tests
from src.hr import star_check
from src.rooms import (init_db, room_exists, create_room, join_room, add_question,
                       get_questions, get_submission, save_submission, answers_for,
                       leaderboard)
from src.profile import load_profile, save_profile
from src.theme import apply_theme
from src.extras import (dashboard, roles_page, roadmap_page, achievements_page,
                        daily_page, resume_page, settings_page)
from src.landing import landing_page
from src.auth import require_login, logout

st.set_page_config(page_title="PrepIQ", page_icon="🎯", layout="wide")
if not st.session_state.get("username"):
    if landing_page():
        st.stop()
    require_login()

@st.cache_data
def load_questions():
    return pd.read_csv("data/questions.csv").fillna("")


questions = load_questions()
interview_qs = questions[questions["topic"] != "HR"]
hr_qs = questions[questions["topic"] == "HR"]

load_profile()


def sec_hist(section):
    return [h for h in st.session_state.history
            if h["section"] == section and not h.get("archived")]


def pick_next(section, qdf):
    r = recommend(qdf, sec_hist(section))
    st.session_state[f"{section}_cur"] = None if r is None else r.to_dict()
    st.session_state[f"{section}_last"] = None


# ---------------------------------------------------------------- Interview / HR
def qa_section(section, qdf, session_len, is_hr=False):
    ss = st.session_state
    cur_k, last_k = f"{section}_cur", f"{section}_last"
    if qdf.empty:
        st.warning("No questions found for this section. Check data/questions.csv.")
        return
    if cur_k not in ss:
        pick_next(section, qdf)

    hist = sec_hist(section)
    n = len(hist)
    last = ss[last_k]
    q = ss[cur_k]

    if last is not None:
        st.metric("Your score", f"{last['score']} / 5")
        if last["missing"]:
            st.warning("Missing key points: " + ", ".join(last["missing"]))
        else:
            st.success("You covered all the key points!")
        d = last.get("delivery")
        if d:
            c1, c2, c3 = st.columns(3)
            c1.metric("Speaking pace", f"{d['wpm']} wpm")
            c2.metric("Filler words", d["fillers"])
            c3.metric("Words spoken", d["words"])
            st.caption("A comfortable pace is about 120-160 words per minute.")
        if is_hr and last.get("star"):
            s = last["star"]
            st.markdown("**Structure check (STAR works best for behavioral questions)**")
            cols = st.columns(4)
            for col, (part, ok) in zip(cols, s["found"].items()):
                col.markdown(("✅ " if ok else "❌ ") + part)
            absent = [p for p, ok in s["found"].items() if not ok]
            if absent:
                st.info("Try adding: " + ", ".join(absent) +
                        ". Tell a short story: Situation, Task, Action, Result.")
            if s["words"] < 40:
                st.info("Your answer is short. Aim for 60-150 words.")
        with st.expander("See a model answer"):
            st.write(last["reference"])
        if st.button("Next question ➡️", key=f"{section}_next"):
            pick_next(section, qdf)
            st.rerun()

    elif n > 0 and (n >= session_len or q is None):
        st.success(f"🎉 Round complete! You answered {n} questions.")
        avg, strong, weak = build_report(hist)
        st.metric("Average score", round(sum(h["score"] for h in hist) / n, 2))
        st.markdown("**💪 Strong:** " + (", ".join(strong) or "Not enough data yet"))
        st.markdown("**⚠️ Weak:** " + (", ".join(weak) or "None so far"))
        tm = top_missing(hist)
        st.markdown("**📌 Improve next:** " +
                    (", ".join(f"{k} ({c})" for k, c in tm) or "Nothing missing"))
        if st.button("Start a new round", key=f"{section}_restart"):
            for h in ss.history:
                if h["section"] == section:
                    h["archived"] = True
            ss.pop(cur_k, None)
            ss.pop(last_k, None)
            st.rerun()

    elif q is None:
        st.info("No questions available.")

    else:
        st.progress(n / session_len, text=f"Question {n + 1} of {session_len}")
        st.subheader(q["question"])
        st.caption(f"{q['topic']} · {q['difficulty']}")
        if st.toggle("🔊 Read question aloud", key=f"{section}_tts"):
            st.audio(speak(q["question"]), format="audio/mp3")

        mode = st.radio("Answer by", ["⌨️ Type", "🎤 Speak"], horizontal=True,
                        key=f"{section}_mode")
        key = f"{section}_ans_{n}"
        used_voice = False
        if mode.startswith("🎤"):
            audio = st.audio_input("Record your answer", key=f"{section}_aud_{n}")
            if audio is not None:
                tkey = f"{section}_tr_{n}_{hash(audio.getvalue())}"
                if tkey not in ss:
                    with st.spinner("Transcribing..."):
                        ss[tkey] = transcribe(audio)
                        ss[f"{section}_dur_{n}"] = duration_seconds(audio)
                    ss[key] = ss[tkey]
                used_voice = True
                if not ss[tkey]:
                    st.warning("Couldn't understand the audio. Try again or type.")

        ans = st.text_area("Your answer (you can edit the transcript)", height=180, key=key)
        if st.button("Submit answer", key=f"{section}_submit"):
            if not ans.strip():
                st.warning("Please type or record an answer first.")
            else:
                with st.spinner("Scoring..."):
                    s = score_answer(ans, q["reference_answer"], q["keywords"])
                miss = missing_keywords(ans, q["keywords"])
                delivery = None
                if used_voice and f"{section}_dur_{n}" in ss:
                    delivery = delivery_stats(ans, ss[f"{section}_dur_{n}"])
                ss.history.append({"section": section, "qid": int(q["qid"]), "topic": q["topic"],
                                   "difficulty": q["difficulty"], "question": q["question"],
                                   "score": s, "missing": miss})
                ss[last_k] = {"score": s, "missing": miss, "reference": q["reference_answer"],
                              "delivery": delivery,
                              "star": star_check(ans) if is_hr else None}
                st.rerun()


# ---------------------------------------------------------------- Aptitude
def aptitude_section():
    ss = st.session_state
    df = load_aptitude()
    cat = st.selectbox("Category", ["All"] + sorted(df["category"].unique()))
    done = {h["qid"] for h in sec_hist("Aptitude")}
    pool = df[~df["qid"].isin(done)]
    if cat != "All":
        pool = pool[pool["category"] == cat]

    last = ss.get("Aptitude_last")
    if last is not None:
        if last["ok"]:
            st.success("✅ Correct!")
        else:
            st.error("❌ Wrong. Correct answer: " + last["correct"])
        st.info("💡 " + last["explain"])
        st.caption(f"Time taken: {last['secs']} seconds")
        if st.button("Next question ➡️", key="apt_next"):
            ss["Aptitude_last"] = None
            st.rerun()
        return

    if pool.empty:
        st.success("You've finished all questions here! Check My Report.")
        return

    if ss.get("apt_qid") is None or ss["apt_qid"] not in pool["qid"].values:
        ss["apt_qid"] = int(pool.sample(1).iloc[0]["qid"])
        ss["apt_start"] = time.time()
    q = df[df["qid"] == ss["apt_qid"]].iloc[0]

    st.caption(q["category"])
    st.subheader(q["question"])
    choice = st.radio("Choose one", ["a", "b", "c", "d"], index=None,
                      key=f"apt_choice_{int(q['qid'])}",
                      format_func=lambda k: f"{k.upper()}. {q[k]}")
    if st.button("Submit", key="apt_submit"):
        if choice is None:
            st.warning("Pick an option first.")
        else:
            secs = round(time.time() - ss.get("apt_start", time.time()))
            ok = choice == q["answer"]
            ss.history.append({"section": "Aptitude", "qid": int(q["qid"]), "topic": q["category"],
                               "difficulty": "-", "question": q["question"],
                               "score": 5.0 if ok else 0.0, "missing": [], "secs": secs})
            ss["Aptitude_last"] = {"ok": ok, "secs": secs, "explain": q["explanation"],
                                   "correct": f"{q['answer'].upper()}. {q[q['answer']]}"}
            st.rerun()


# ---------------------------------------------------------------- Coding
def coding_section():
    ss = st.session_state
    titles = [f"{p['id']}. {p['title']} ({p['difficulty']})" for p in PROBLEMS]
    idx = st.selectbox("Pick a problem", range(len(PROBLEMS)), format_func=lambda i: titles[i])
    p = PROBLEMS[idx]
    st.subheader(p["title"])
    st.caption(f"{p['topic']} · {p['difficulty']}")
    st.text(p["description"])
    with st.expander("💡 Hint"):
        st.write(p["hint"])
    code = st.text_area("Your code", value=p["starter"], height=260, key=f"code_{p['id']}")

    if st.button("▶ Run tests", key=f"run_{p['id']}"):
        with st.spinner("Running..."):
            res = run_tests(code, p["func"], p["tests"])
        if "error" in res:
            st.error(res["error"])
            return
        rs = res["results"]
        passed = sum(1 for r in rs if r["ok"])
        st.metric("Tests passed", f"{passed} / {len(rs)}")
        for i, r in enumerate(rs, 1):
            msg = f"Test {i}: input {r['args']} → expected {r['expected']!r}, got {r['got']!r}"
            if r["ok"]:
                st.success(msg)
            else:
                st.error(msg)
        ss.history = [h for h in ss.history
                      if not (h["section"] == "Coding" and h["qid"] == p["id"])]
        ss.history.append({"section": "Coding", "qid": p["id"], "topic": p["topic"],
                           "difficulty": p["difficulty"], "question": p["title"],
                           "score": round(5 * passed / len(rs), 1), "missing": []})
        if passed == len(rs):
            st.balloons()


# ---------------------------------------------------------------- Report
def report_section():
    hist = st.session_state.history
    if not hist:
        st.info("Practice in any section to see your report.")
        return
    df = pd.DataFrame(hist)
    c1, c2, c3 = st.columns(3)
    c1.metric("Questions attempted", len(df))
    c2.metric("Overall average", round(df["score"].mean(), 2))
    c3.metric("Topics covered", df["topic"].nunique())

    sec = df.groupby("section")["score"].mean().round(2).reset_index()
    st.plotly_chart(px.bar(sec, x="section", y="score", range_y=[0, 5],
                           title="Average score by section"))
    avg, strong, weak = build_report(hist)
    st.plotly_chart(px.bar(avg.reset_index(), x="topic", y="score", range_y=[0, 5],
                           title="Average score by topic"))
    st.markdown("**💪 Strong:** " + (", ".join(strong) or "Not enough data yet"))
    st.markdown("**⚠️ Weak:** " + (", ".join(weak) or "None so far"))
    tm = top_missing(hist)
    st.markdown("**📌 Improve next (most-missed concepts):** " +
                (", ".join(f"{k} ({c})" for k, c in tm) or "Nothing missing"))
    st.dataframe(df[["section", "topic", "question", "score"]])

# ---------------------------------------------------------------- Practice Together
@st.fragment(run_every=5)
def live_board(code):
    df = leaderboard(code)
    st.dataframe(df, hide_index=True, width="stretch")
    st.caption("Updates automatically every 5 seconds.")


def rooms_section():
    ss = st.session_state
    init_db()
    if "room" not in ss:
        ss.room = None

    # ----- Not in a room yet
    if ss.room is None:
        name = st.text_input("Your name", key="rm_name")
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Create a room")
            if st.button("Create room"):
                if not name.strip():
                    st.warning("Enter your name first.")
                else:
                    ss.room = create_room(name.strip())
                    ss.room_name = name.strip()
                    st.rerun()
        with c2:
            st.subheader("Join a room")
            code_in = st.text_input("Room code", key="rm_code")
            if st.button("Join room"):
                if not name.strip():
                    st.warning("Enter your name first.")
                elif not room_exists(code_in):
                    st.error("No room with that code. Check it and try again.")
                else:
                    ss.room = join_room(code_in, name.strip())
                    ss.room_name = name.strip()
                    st.rerun()
        return

    # ----- Inside a room
    code, me = ss.room, ss.room_name
    st.success(f"Room code: **{code}**   ·   You are **{me}**")
    st.caption("Friends on the same Wi-Fi open the Network URL from your terminal "
               "and join with this code.")
    if st.button("Leave room"):
        ss.room = None
        st.rerun()

    t1, t2, t3 = st.tabs(["Practice", "Add questions", "Leaderboard"])

    with t2:
        st.markdown("**Add from the PrepIQ question bank**")
        bank = pd.concat([interview_qs, hr_qs]).reset_index(drop=True)
        picks = st.multiselect("Choose questions", list(bank.index),
                               format_func=lambda i: f"[{bank.loc[i, 'topic']}] {bank.loc[i, 'question']}")
        if st.button("Add selected to room"):
            added = 0
            for i in picks:
                r = bank.loc[i]
                added += add_question(code, r["topic"], r["question"],
                                      r["reference_answer"], r["keywords"], me)
            st.success(f"Added {added} question(s).")
        st.divider()
        st.markdown("**Or write your own question for the group**")
        with st.form("custom_q", clear_on_submit=True):
            topic = st.text_input("Topic (e.g. SQL)")
            qtext = st.text_input("Question")
            ref = st.text_area("Model answer (used for scoring)")
            kws = st.text_input("Key points, separated by ;  (e.g. unique;row;null)")
            if st.form_submit_button("Add question"):
                if not (topic.strip() and qtext.strip() and ref.strip() and kws.strip()):
                    st.warning("Fill in all four fields.")
                elif add_question(code, topic.strip(), qtext.strip(), ref.strip(),
                                  kws.strip(), me):
                    st.success("Question added!")
                else:
                    st.info("That question is already in the room.")

    with t1:
        qs = get_questions(code)
        if not qs:
            st.info("No questions yet. Go to 'Add questions' to add some.")
        else:
            idx = st.selectbox("Pick a question", range(len(qs)),
                               format_func=lambda i: f"{i + 1}. {qs[i]['question'][:70]}  (by {qs[i]['author']})")
            q = qs[idx]
            st.subheader(q["question"])
            st.caption(q["topic"])
            mine = get_submission(code, me, q["id"])
            if mine is None:
                ans = st.text_area("Your answer", height=160, key=f"rm_ans_{code}_{q['id']}")
                if st.button("Submit answer", key=f"rm_sub_{q['id']}"):
                    if not ans.strip():
                        st.warning("Type an answer first.")
                    else:
                        with st.spinner("Scoring..."):
                            s = score_answer(ans, q["reference"], q["keywords"])
                        save_submission(code, me, q["id"], ans, s)
                        st.rerun()
            else:
                st.metric("Your score", f"{mine['score']} / 5")
                miss = missing_keywords(mine["answer"], q["keywords"])
                if miss:
                    st.warning("Missing key points: " + ", ".join(miss))
                else:
                    st.success("You covered all the key points!")
                with st.expander("See a model answer"):
                    st.write(q["reference"])
                st.markdown("**How everyone answered**")
                for a in answers_for(code, q["id"]):
                    with st.expander(f"{a['name']}  ·  {a['score']} / 5"):
                        st.write(a["answer"])
                st.button("Refresh answers", key=f"rm_ref_{q['id']}")

    with t3:
        live_board(code)
# ---------------------------------------------------------------- Layout
apply_theme()
if landing_page():
    st.stop()
P = {}


def reports_page():
    report_section()
    if st.session_state.history:
        st.download_button("⬇️ Download my progress (CSV)",
                           pd.DataFrame(st.session_state.history).to_csv(index=False),
                           "prepiq_progress.csv", "text/csv")


def p_dash():
    dashboard(P)


def p_mock():
    st.header("🎤 AI Mock Interview")
    qa_section("Interview", interview_qs, 5)


def p_coding():
    st.header("💻 Coding Practice")
    coding_section()


def p_aptitude():
    st.header("🧮 Aptitude & Reasoning")
    aptitude_section()


def p_hr():
    st.header("🤝 HR Practice")
    qa_section("HR", hr_qs, 4, is_hr=True)


def p_resume():
    st.header("📄 Resume Analyzer")
    resume_page()


def p_roles():
    st.header("💼 Job Role Preparation")
    roles_page(P)


def p_roadmap():
    st.header("🗺️ Learning Roadmap")
    roadmap_page()


def p_reports():
    st.header("📊 Performance Reports")
    reports_page()


def p_ach():
    st.header("🏆 Achievements")
    achievements_page()


def p_daily():
    st.header("📅 Daily Challenge")
    daily_page(P)


def p_rooms():
    st.header("👥 Practice Together")
    rooms_section()


def p_settings():
    st.header("⚙️ Settings")
    settings_page()


defs = [("dash", p_dash, "Dashboard", "🏠"), ("mock", p_mock, "AI Mock Interview", "🎤"),
        ("coding", p_coding, "Coding Practice", "💻"),
        ("aptitude", p_aptitude, "Aptitude & Reasoning", "🧮"),
        ("hr", p_hr, "HR Practice", "🤝"), ("resume", p_resume, "Resume Analyzer", "📄"),
        ("roles", p_roles, "Job Role Preparation", "💼"),
        ("roadmap", p_roadmap, "Learning Roadmap", "🗺️"),
        ("reports", p_reports, "Performance Reports", "📊"),
        ("ach", p_ach, "Achievements", "🏆"), ("daily", p_daily, "Daily Challenge", "📅"),
        ("rooms", p_rooms, "Practice Together", "👥"), ("settings", p_settings, "Settings", "⚙️")]
for key, fn, title, icon in defs:
    P[key] = st.Page(fn, title=title, icon=icon, url_path=key, default=(key == "dash"))

nav = st.navigation({
    "": [P["dash"], P["mock"]],
    "Practice Hub": [P["coding"], P["aptitude"], P["hr"]],
    "Grow": [P["resume"], P["roles"], P["roadmap"], P["reports"], P["ach"], P["daily"]],
    "Connect": [P["rooms"]],
    "Settings": [P["settings"]],
})
st.sidebar.divider()
st.sidebar.caption(f"👤 Signed in as {st.session_state.get('username', '')}")
if st.sidebar.button("Log out"):
    logout()
    st.rerun()
nav.run()
save_profile()