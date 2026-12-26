import html
import os
import re
import pandas as pd
import streamlit as st
import plotly.express as px
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.profile import stats, today_count, profile_path
from src.theme import card, stat_tile

ROLES = {
    "Data Analyst": ["SQL", "Statistics", "Python", "Data Interpretation", "Logical"],
    "Data Scientist": ["Python", "Statistics", "Machine Learning", "SQL", "Coding"],
    "Software Developer": ["Python", "Coding", "Logical", "Quantitative", "HR"],
    "Business Analyst": ["SQL", "Statistics", "Data Interpretation", "Verbal", "HR"],
}
ROLE_SKILLS = {
    "Data Analyst": ["sql", "excel", "python", "pandas", "tableau", "power bi",
                     "statistics", "data visualization", "etl"],
    "Data Scientist": ["python", "machine learning", "statistics", "pandas", "numpy",
                       "scikit-learn", "sql", "deep learning", "nlp"],
    "Software Developer": ["python", "java", "git", "sql", "html", "css", "javascript",
                           "flask", "docker"],
    "Business Analyst": ["sql", "excel", "tableau", "power bi", "statistics",
                         "communication", "data visualization", "leadership"],
}
SKILLS = sorted({s for v in ROLE_SKILLS.values() for s in v} |
                {"c++", "react", "streamlit", "tensorflow", "pytorch", "matplotlib",
                 "seaborn", "mysql", "mongodb", "aws", "teamwork"})

TOPIC_PAGE = {"Python": "mock", "SQL": "mock", "Statistics": "mock",
              "Machine Learning": "mock", "HR": "hr", "Quantitative": "aptitude",
              "Logical": "aptitude", "Verbal": "aptitude",
              "Data Interpretation": "aptitude", "Coding": "coding"}
PAGE_NAME = {"mock": "AI Mock Interview", "hr": "HR Practice",
             "aptitude": "Aptitude & Reasoning", "coding": "Coding Practice"}


def where(req):
    return PAGE_NAME[TOPIC_PAGE.get(req, "coding")]


# ------------------------------------------------------------ helpers
def skill_pct(history, req):
    rows = [h["score"] for h in history if h["topic"] == req or h["section"] == req]
    return None if not rows else round(100 * sum(rows) / (5 * len(rows)))


def role_progress(history, role):
    vals = [skill_pct(history, r) or 0 for r in ROLES[role]]
    return round(sum(vals) / len(vals))


def pick_role(key):
    roles = list(ROLES)
    cur = st.session_state.get("target_role", roles[0])
    role = st.selectbox("Target role", roles, index=roles.index(cur), key=key)
    st.session_state["target_role"] = role
    return role


def recommendations():
    h = st.session_state.history
    recs = []
    scored = sorted((skill_pct(h, t), t) for t in {x["topic"] for x in h})
    for p, t in scored[:2]:
        if p < 70:
            recs.append((f"Practice {t} questions" + (" (High Priority)" if p < 50 else ""),
                         TOPIC_PAGE.get(t, "coding")))
    if sum(1 for x in h if x["section"] == "Interview") < 5:
        recs.append(("Take a full mock interview", "mock"))
    if not recs:
        recs = [("Try a coding problem", "coding"), ("Solve an aptitude question", "aptitude"),
                ("Practice an HR answer", "hr")]
    return recs[:3]


def badges():
    ss = st.session_state
    h = ss.history
    s = stats()
    coding_full = sum(1 for x in h if x["section"] == "Coding" and x["score"] >= 5)
    apt_ok = sum(1 for x in h if x["section"] == "Aptitude" and x["score"] >= 5)
    interview_n = sum(1 for x in h if x["section"] == "Interview")
    return [
        ("🚀", "First Step", "Answer your first question", len(h) >= 1),
        ("💻", "Coding Pro", "Pass all tests in 3 coding problems", coding_full >= 3),
        ("🧮", "Aptitude Ace", "Get 5 aptitude questions right", apt_ok >= 5),
        ("🔥", "Consistency", "Practice 3 days in a row", s["streak"] >= 3),
        ("🎯", "High Accuracy", "80%+ accuracy over 10+ questions", len(h) >= 10 and s["acc"] >= 80),
        ("🎤", "Interview Ready", "Answer 5 interview questions", interview_n >= 5),
        ("🤝", "Social Learner", "Join a practice room", bool(ss.get("room"))),
        ("⭐", "Rising Star", "Earn 500 points", s["points"] >= 500),
    ]


# ------------------------------------------------------------ dashboard
def dashboard(P):
    ss = st.session_state
    s = stats()
    st.markdown(
        f'<div class="hero"><h1>👋 Welcome back, <span>{html.escape(ss.user_name)}</span>!</h1>'
        f'<div class="small">Your AI-powered career prep companion</div></div>',
        unsafe_allow_html=True)

    c = st.columns(4)
    with c[0]:
        stat_tile("Practice Done", s["done"], "🎯")
    with c[1]:
        stat_tile("Accuracy", f"{s['acc']}%", "✅")
    with c[2]:
        stat_tile("Current Streak", f"{s['streak']} days", "🔥")
    with c[3]:
        stat_tile("Total Points", f"{s['points']:,}", "🏅")

    st.subheader("Choose Your Practice")
    items = [("🎤", "AI Mock Interview", "Real-time interview with AI feedback", "mock"),
             ("💻", "Coding Practice", "Solve problems and run test cases", "coding"),
             ("🧮", "Aptitude & Reasoning", "Quant, logical and verbal practice", "aptitude"),
             ("🤝", "HR Practice", "Behavioral and HR questions", "hr"),
             ("📄", "Resume Analyzer", "Get feedback on your resume", "resume")]
    for col, (ic, title, desc, key) in zip(st.columns(5), items):
        with col:
            card(f"<div style='font-size:1.8rem'>{ic}</div><b>{title}</b>"
                 f"<div class='small'>{desc}</div>")
            if st.button("Open →", key=f"go_{key}"):
                st.switch_page(P[key])

    left, right = st.columns([3, 2])
    with left:
        st.subheader("Your Progress")
        if ss.history:
            df = pd.DataFrame({"Attempt": range(1, len(ss.history) + 1),
                               "Score": [x["score"] * 20 for x in ss.history]})
            df["Running average (%)"] = df["Score"].expanding().mean().round(1)
            st.plotly_chart(px.area(df, x="Attempt", y="Running average (%)", range_y=[0, 100]),
                            width="stretch")
        else:
            st.info("Answer a few questions and your progress chart appears here.")
        st.subheader("Job Role Preparation")
        for role in ROLES:
            pct = role_progress(ss.history, role)
            st.markdown(f"**{role}** · {pct}% prepared")
            st.progress(pct / 100)
    with right:
        st.subheader("Daily Challenge")
        n = today_count()
        st.progress(min(n, 5) / 5, text=f"{n} / 5 questions today")
        if st.button("Open challenge →", key="go_daily"):
            st.switch_page(P["daily"])
        st.subheader("Achievements")
        got = [b for b in badges() if b[3]]
        if got:
            st.markdown("  ".join(f"{b[0]} {b[1]}" for b in got[:4]))
        else:
            st.caption("No badges yet. Start practicing!")
        if st.button("View all →", key="go_ach"):
            st.switch_page(P["ach"])

    st.subheader("Recommended for You")
    for i, (label, key) in enumerate(recommendations()):
        if st.button(f"✔  {label}  →", key=f"rec_{i}"):
            st.switch_page(P[key])


# ------------------------------------------------------------ roles / roadmap
def roles_page(P):
    role = pick_role("roles_pick")
    h = st.session_state.history
    st.metric("Overall readiness", f"{role_progress(h, role)}%")
    st.progress(role_progress(h, role) / 100)
    for req in ROLES[role]:
        p = skill_pct(h, req)
        st.markdown(f"**{req}** · {'not started' if p is None else str(p) + '%'} · "
                    f"practice in *{where(req)}*")
        st.progress((p or 0) / 100)
    if st.button("🗺️ Build my roadmap"):
        st.switch_page(P["roadmap"])


def roadmap_page():
    role = pick_role("roadmap_pick")
    h = st.session_state.history
    ranked = sorted(ROLES[role], key=lambda r: -1 if skill_pct(h, r) is None else skill_pct(h, r))
    rows = []
    for i, req in enumerate(ranked, 1):
        p = skill_pct(h, req)
        rows.append({"Day": f"Day {i}", "Focus": req, "Where": where(req),
                     "Now": "not started" if p is None else f"{p}%", "Goal": "Reach 70%+"})
    rows.append({"Day": "Day 6", "Focus": "Full mock interview (try voice)",
                 "Where": "AI Mock Interview", "Now": "-", "Goal": "Finish 5 questions, avg 3.5+"})
    rows.append({"Day": "Day 7", "Focus": "HR practice and review report",
                 "Where": "HR Practice / Reports", "Now": "-", "Goal": "Use STAR in every answer"})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.caption("Your weakest skills come first, and the plan updates as you practice.")


# ------------------------------------------------------------ achievements / daily
def achievements_page():
    items = badges()
    st.metric("Unlocked", f"{sum(1 for b in items if b[3])} / {len(items)}")
    cols = st.columns(4)
    for i, (ic, name, desc, ok) in enumerate(items):
        with cols[i % 4]:
            cls = "" if ok else "off"
            st.markdown(f'<div class="badge {cls}"><div class="ic">{ic}</div><b>{name}</b>'
                        f'<div class="small">{desc}</div></div>', unsafe_allow_html=True)


def daily_page(P):
    n = today_count()
    s = stats()
    st.markdown("**Today's challenge:** answer 5 questions in any section.")
    st.progress(min(n, 5) / 5, text=f"{n} / 5 done today")
    st.metric("Current streak", f"{s['streak']} days")
    if n >= 5:
        st.success("🎉 Challenge complete! Come back tomorrow to keep your streak.")
    c1, c2, c3 = st.columns(3)
    for col, (label, key) in zip((c1, c2, c3), [("💻 Coding", "coding"),
                                                ("🧮 Aptitude", "aptitude"),
                                                ("🎤 Interview", "mock")]):
        with col:
            if st.button(label, key=f"daily_{key}"):
                st.switch_page(P[key])


# ------------------------------------------------------------ resume analyzer
def read_resume(file):
    name = file.name.lower()
    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            return "\n".join((p.extract_text() or "") for p in PdfReader(file).pages)
        except Exception:
            return ""
    return file.read().decode("utf-8", errors="ignore")


def analyze(text, role, jd):
    t = text.lower()
    found = [s for s in SKILLS
             if re.search(r"(?<![a-z0-9])" + re.escape(s) + r"(?![a-z0-9])", t)]
    req = ROLE_SKILLS[role]
    have = [s for s in req if s in found]
    missing = [s for s in req if s not in found]
    match = round(100 * len(have) / len(req))
    sections = {"Education": "education" in t, "Projects": "project" in t,
                "Experience": "experience" in t or "internship" in t,
                "Skills": "skills" in t, "Certifications": "certif" in t}
    email = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text))
    phone = bool(re.search(r"\+?\d[\d\s-]{8,}\d", text))
    pcts = re.findall(r"\d+(?:\.\d+)?\s?%", text)
    words = len(text.split())
    score = (0.4 * match + 6 * sum(sections.values()) + 5 * email + 5 * phone
             + (10 if len(pcts) >= 2 else 0) + (10 if 250 <= words <= 900 else 0))
    sim = None
    if jd.strip():
        v = TfidfVectorizer(stop_words="english").fit_transform([text, jd])
        sim = round(100 * float(cosine_similarity(v[0], v[1])[0][0]))
    return {"score": round(score), "match": match, "have": have, "missing": missing,
            "found": found, "sections": sections, "email": email, "phone": phone,
            "metrics": len(pcts), "words": words, "sim": sim}


def resume_page():
    role = pick_role("resume_pick")
    up = st.file_uploader("Upload your resume (PDF or TXT)", type=["pdf", "txt"])
    pasted = st.text_area("...or paste your resume text", height=160)
    jd = st.text_area("Optional: paste a job description to compare", height=100)
    if st.button("Analyze resume"):
        text = (read_resume(up) if up else "") or pasted
        if len(text.split()) < 30:
            st.warning("Couldn't read enough text. Paste your resume text instead.")
            return
        r = analyze(text, role, jd)
        c1, c2, c3 = st.columns(3)
        c1.metric("Resume score", f"{r['score']} / 100")
        c2.metric(f"Skill match for {role}", f"{r['match']}%")
        c3.metric("Job description match", "n/a" if r["sim"] is None else f"{r['sim']}%")
        st.markdown("**✅ Skills found:** " + (", ".join(r["have"]) or "none of the role's key skills"))
        st.markdown("**❌ Missing for this role:** " + (", ".join(r["missing"]) or "nothing, great!"))
        st.markdown("**Sections**")
        cols = st.columns(5)
        for col, (name, ok) in zip(cols, r["sections"].items()):
            col.markdown(("✅ " if ok else "❌ ") + name)
        tips = []
        if not r["email"]:
            tips.append("Add a professional email address.")
        if not r["phone"]:
            tips.append("Add a phone number.")
        if r["metrics"] < 2:
            tips.append("Add numbers to your projects, for example 'improved accuracy by 12%'.")
        if r["words"] < 250:
            tips.append("Your resume is short. Add project details and tools used.")
        if r["words"] > 900:
            tips.append("Your resume is long. Freshers should aim for one page.")
        for m in r["missing"][:3]:
            tips.append(f"If you know {m}, add it. If not, learn it for this role.")
        for tip in tips:
            st.info(tip)
        st.caption("This is a keyword and TF-IDF similarity check, not a hiring decision.")


# ------------------------------------------------------------ settings
def settings_page():
    ss = st.session_state
    st.caption(f"Signed in as **{ss.get('username', '')}**")
    name = st.text_input("Display name", ss.user_name)
    if st.button("Save name"):
        ss.user_name = name.strip() or "Student"
        st.success("Saved!")
    st.divider()
    st.subheader("Reset progress")
    sure = st.checkbox("I understand this deletes all my history, streak and points")
    if sure and st.button("Delete my progress"):
        path = profile_path()
        if os.path.exists(path):
            os.remove(path)
        keep = ("username", "display_name", "entered")
        for k in list(ss.keys()):
            if k not in keep:
                del ss[k]
        st.rerun()