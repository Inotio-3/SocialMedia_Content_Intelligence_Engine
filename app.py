import streamlit as st
from app_pages import landing, dashboard
from utils.data_utils import load_platform_data

st.set_page_config(
    page_title="Content Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    .block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1500px;}
    [data-testid="stHeader"] {background: transparent;}
    .hero-kicker {color: #64748b; font-size: .78rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase;}
    .hero-title {font-size: clamp(2rem, 4vw, 3rem); font-weight: 750; letter-spacing: -.04em; line-height: 1.08; color: var(--text-color);}
    .hero-subtitle {font-size: 1.05rem; color: #64748b; max-width: 760px;}
    .platform-card {border: 1px solid rgba(120,130,150,.25); border-radius: 18px; padding: 1.25rem; min-height: 190px; background: var(--secondary-background-color);}
    .platform-mark {display:inline-flex; width:44px; height:44px; align-items:center; justify-content:center; border-radius:12px; color:white; font-weight:800; font-size:1.2rem; margin-bottom:.8rem;}
    .muted {color:#64748b;}
    div[data-testid="stMetric"] {background:var(--secondary-background-color); border:1px solid rgba(120,130,150,.18); padding:14px 16px; border-radius:14px;}
    div[data-testid="stPlotlyChart"] {border-radius:14px;}
    .section-note {color:#64748b; font-size:.88rem; margin-top:-.35rem;}
    .stButton>button {border-radius:10px; font-weight:600;}
    div[data-testid="stDateInput"] label, div[data-testid="stSelectbox"] label {font-weight:600;}
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "landing"
if "platform" not in st.session_state:
    st.session_state.platform = None

if st.session_state.page == "landing":
    landing.render()
else:
    platform = st.session_state.platform
    if not platform:
        st.session_state.page = "landing"
        st.rerun()
    dashboard.render(platform)
