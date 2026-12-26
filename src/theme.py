import streamlit as st

CSS = """
<style>
.block-container {padding-top: 2rem; max-width: 1250px;}
.card {background: linear-gradient(145deg,#1d1740,#161233); border: 1px solid #2e2760;
       border-radius: 16px; padding: 16px 18px; margin-bottom: 8px; min-height: 120px;}
.stat {background: #1d1740; border: 1px solid #2e2760; border-radius: 14px; padding: 14px 16px;}
.stat .label {color: #a9a3d6; font-size: 0.8rem;}
.stat .value {font-size: 1.7rem; font-weight: 700; color: #fff;}
.hero {background: linear-gradient(120deg,#2a1f63,#4b2a8f); border-radius: 18px;
       padding: 24px 28px; margin-bottom: 16px;}
.hero h1 {margin: 0; font-size: 2rem; padding: 0;}
.hero span {color: #c9b8ff;}
.badge {text-align: center; padding: 14px; border-radius: 14px; background: #1d1740;
        border: 1px solid #2e2760; margin-bottom: 10px; min-height: 130px;}
.badge.off {opacity: 0.35; filter: grayscale(1);}
.badge .ic {font-size: 2.2rem;}
.small {color: #a9a3d6; font-size: 0.85rem;}
</style>
"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)


def stat_tile(label, value, icon=""):
    st.markdown(f'<div class="stat"><div class="label">{icon} {label}</div>'
                f'<div class="value">{value}</div></div>', unsafe_allow_html=True)


def card(html_text):
    st.markdown(f'<div class="card">{html_text}</div>', unsafe_allow_html=True)