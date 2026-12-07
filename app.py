from pathlib import Path
import streamlit as st

from utils.data_utils import load_data, validate_data
from utils.display_utils import inject_global_styles, month_label
from app_pages.overview import render_overview
from app_pages.insights import render_insights
from app_pages.trends import render_trends

APP_DIR = Path(__file__).parent
DATA_PATH = APP_DIR / "data" / "posts.csv"

st.set_page_config(
    page_title="Marketing Trends Analyzer",
    page_icon="📊",
    layout="wide",
)
inject_global_styles()

st.sidebar.title("📊 Insight and Trends")
st.sidebar.caption("LinkedIn Content Intelligence — POC")

if not DATA_PATH.exists():
    st.error("CSV file not found.")
    st.info("Place your CSV at `data/posts.csv` inside the project folder. See README.md for instructions.")
    st.stop()

try:
    df = load_data(str(DATA_PATH), DATA_PATH.stat().st_mtime)
except Exception as exc:
    st.error(f"Could not load the CSV: {exc}")
    st.info("Check that the file is named `posts.csv` and contains all required columns.")
    st.stop()

valid = validate_data(df)
if valid.empty:
    st.error("No usable dates were found in `posted_at`. Check the date format in your CSV.")
    st.stop()

# Month values remain in YYYY-MM format internally for sorting and calculations.
months = sorted(valid["month"].dropna().unique().tolist())
years = sorted({int(month[:4]) for month in months}, reverse=True)

year_signature = tuple(years)
if (
    "selected_year" not in st.session_state
    or st.session_state.selected_year not in years
    or st.session_state.get("available_years_signature") != year_signature
):
    st.session_state.selected_year = years[0]
    st.session_state.available_years_signature = year_signature
if "selected_month" not in st.session_state or st.session_state.selected_month not in months:
    st.session_state.selected_month = months[-1]
if int(st.session_state.selected_month[:4]) not in years:
    st.session_state.selected_month = months[-1]
if "page" not in st.session_state:
    st.session_state.page = "Overview"
if "nav_radio" not in st.session_state:
    st.session_state.nav_radio = st.session_state.page

def _back_to_overview():
    st.session_state.page = "Overview"
    st.session_state.nav_radio = "Overview"

st.sidebar.markdown("---")
page_options = ["Overview", "Insights", "Trends"]
if st.session_state.page not in page_options:
    st.session_state.page = "Overview"
page = st.sidebar.radio(
    "Navigation",
    page_options,
    index=page_options.index(st.session_state.page),
    key="nav_radio",
)
st.session_state.page = page

st.sidebar.markdown("---")
st.sidebar.caption(f"Selected month: **{month_label(st.session_state.selected_month, include_year=True)}**")
st.sidebar.button(
    "Back to monthly overview",
    use_container_width=True,
    on_click=_back_to_overview,
)

if page == "Overview":
    render_overview(df, valid, years, months)
elif page == "Insights":
    render_insights(valid, st.session_state.selected_month)
else:
    render_trends(valid)
