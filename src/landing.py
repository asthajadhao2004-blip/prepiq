import streamlit as st

CSS = """<style>
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {display: none;}
@keyframes fadeUp {from {opacity: 0; transform: translateY(24px);} to {opacity: 1; transform: none;}}
@keyframes floaty {0%, 100% {transform: translateY(0);} 50% {transform: translateY(-10px);}}
.lp-hero {text-align: center; padding: 60px 10px 20px; border-radius: 24px;
  background: radial-gradient(circle at 50% 0%, rgba(139,92,246,0.45), transparent 62%);}
.lp-pill {display: inline-block; padding: 6px 16px; border: 1px solid #2e2760; border-radius: 999px;
  color: #a9a3d6; font-size: 0.85rem; background: rgba(26,21,53,0.7); animation: fadeUp .6s both;}
.lp-hero h1 {font-size: clamp(2.2rem, 6vw, 4.2rem); line-height: 1.1; font-weight: 800;
  margin: 22px 0 0; padding: 0; animation: fadeUp .7s both;}
.lp-grad {background: linear-gradient(90deg, #c4b5fd, #8b5cf6, #f0abfc);
  -webkit-background-clip: text; background-clip: text; color: transparent;}
.lp-sub {max-width: 640px; margin: 20px auto 10px; color: #a9a3d6; font-size: 1.1rem;
  animation: fadeUp .8s both;}
.lp-preview {max-width: 720px; margin: 30px auto 10px; padding: 20px; border-radius: 20px; text-align: left;
  background: linear-gradient(145deg, #1d1740, #161233); border: 1px solid #2e2760;
  box-shadow: 0 30px 80px rgba(80,40,180,0.35); animation: floaty 5s ease-in-out infinite;}
.lp-title {color: #a9a3d6; font-size: 0.85rem; margin-bottom: 12px;}
.lp-tiles {display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px;}
.lp-tile {background: #221b4d; border-radius: 12px; padding: 10px 12px;}
.lp-tile small {color: #a9a3d6; display: block; font-size: 0.72rem;}
.lp-tile b {font-size: 1.3rem;}
.lp-bar {height: 10px; border-radius: 6px; background: #2a2360; margin-top: 16px; overflow: hidden;}
.lp-bar i {display: block; height: 100%; width: 72%; border-radius: 6px;
  background: linear-gradient(90deg, #8b5cf6, #c4b5fd);}
.lp-cap {color: #a9a3d6; font-size: 0.8rem; margin-top: 8px;}
.lp-h2 {text-align: center; font-size: 2rem; font-weight: 800; margin: 50px 0 6px;}
.lp-p {text-align: center; color: #a9a3d6; margin-bottom: 26px;}
.lp-grid {display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px;}
.lp-card {background: linear-gradient(145deg, #1d1740, #161233); border: 1px solid #2e2760;
  border-radius: 18px; padding: 22px; transition: transform .25s, border-color .25s;}
.lp-card:hover {transform: translateY(-6px); border-color: #8b5cf6;}
.lp-ic {font-size: 2rem; margin-bottom: 8px;}
.lp-card p {color: #a9a3d6; font-size: 0.92rem; margin: 6px 0 0;}
.lp-step {text-align: center; padding: 10px;}
.lp-num {width: 46px; height: 46px; margin: 0 auto 10px; border-radius: 50%; display: flex;
  align-items: center; justify-content: center; font-weight: 800;
  background: linear-gradient(135deg, #8b5cf6, #6d28d9);}
.lp-step p {color: #a9a3d6; font-size: 0.9rem; margin: 6px 0 0;}
.lp-foot {text-align: center; color: #a9a3d6; font-size: 0.85rem; margin: 40px 0 10px;}
</style>"""

FEATURES = [
    ("🎤", "AI Mock Interview", "Type or speak your answer. A trained NLP model scores it and shows the key points you missed."),
    ("💻", "Coding Practice", "Solve problems and run test cases to see what passes."),
    ("🧮", "Aptitude & Reasoning", "Quant, logical, verbal and data interpretation with instant explanations."),
    ("🤝", "HR Practice", "Behavioral questions with a STAR structure check on every answer."),
    ("📄", "Resume Analyzer", "Compare your resume with a target role and see missing skills."),
    ("👥", "Practice Together", "Create a room, share a code, and practice the same questions with friends."),
]
STEPS = [
    ("1", "Pick a section", "Choose interview, coding, aptitude or HR."),
    ("2", "Answer", "Type your answer or record it with your voice."),
    ("3", "Get feedback", "See your score, missing points and delivery stats."),
    ("4", "Improve", "PrepIQ picks your next question from your weakest topic."),
]


def _start_button(key):
    left, mid, right = st.columns([2, 1.3, 2])
    with mid:
        if st.button("Start Practicing →", type="primary", key=key):
            st.session_state.entered = True
            st.rerun()


def landing_page():
    """Shows the landing page. Returns True while the visitor has not entered the app yet."""
    ss = st.session_state
    if ss.get("entered"):
        return False
    name = ss.get("user_name", "Student")
    st.markdown(CSS, unsafe_allow_html=True)

    hero = (
        '<div class="lp-hero">'
        '<span class="lp-pill">✨ Your AI-powered interview coach</span>'
        '<h1>Practice smarter.<br><span class="lp-grad">Get interview-ready.</span></h1>'
        '<div class="lp-sub">Mock interviews, coding, aptitude and HR practice with instant AI feedback. '
        'See where you are strong, where you are weak, and what to improve next.</div>'
        '</div>'
    )
    st.markdown(hero, unsafe_allow_html=True)
    _start_button("start_top")

    preview = (
        '<div class="lp-preview">'
        f'<div class="lp-title">👋 Welcome back, {name}</div>'
        '<div class="lp-tiles">'
        '<div class="lp-tile"><small>Practice Done</small><b>36</b></div>'
        '<div class="lp-tile"><small>Accuracy</small><b>82%</b></div>'
        '<div class="lp-tile"><small>Streak</small><b>7 days</b></div>'
        '<div class="lp-tile"><small>Points</small><b>1,240</b></div>'
        '</div>'
        '<div class="lp-bar"><i></i></div>'
        '<div class="lp-cap">Data Analyst readiness · 72%</div>'
        '</div>'
    )
    st.markdown(preview, unsafe_allow_html=True)

    cards = "".join(
        f'<div class="lp-card"><div class="lp-ic">{i}</div><b>{t}</b><p>{d}</p></div>'
        for i, t, d in FEATURES
    )
    st.markdown('<div class="lp-h2">Everything you need to prepare</div>'
                '<div class="lp-p">One place for every part of your interview prep.</div>'
                f'<div class="lp-grid">{cards}</div>', unsafe_allow_html=True)

    steps = "".join(
        f'<div class="lp-step"><div class="lp-num">{n}</div><b>{t}</b><p>{d}</p></div>'
        for n, t, d in STEPS
    )
    st.markdown('<div class="lp-h2">How it works</div>'
                '<div class="lp-p">Four simple steps, repeated until you feel ready.</div>'
                f'<div class="lp-grid">{steps}</div>', unsafe_allow_html=True)

    st.markdown('<div class="lp-h2">Ready for your next interview?</div>'
                '<div class="lp-p">Answer your first question in under a minute.</div>',
                unsafe_allow_html=True)
    _start_button("start_bottom")
    st.markdown('<div class="lp-foot">© 2026 PrepIQ · Data Science Project Competition</div>',
                unsafe_allow_html=True)
    return True