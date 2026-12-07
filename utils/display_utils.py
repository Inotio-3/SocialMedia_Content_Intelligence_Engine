import calendar
import pandas as pd
import streamlit as st


def month_label(month_value: str, include_year: bool = False) -> str:
    """Convert an internal YYYY-MM value into a reader-friendly month label."""
    period = pd.Period(str(month_value), freq="M")
    label = calendar.month_name[period.month]
    return f"{label} {period.year}" if include_year else label


def month_range_label(month_values) -> str:
    """Describe a consecutive group of months compactly and clearly."""
    values = list(month_values)
    if not values:
        return ""
    first = pd.Period(str(values[0]), freq="M")
    last = pd.Period(str(values[-1]), freq="M")
    if first.year == last.year:
        if first.month == last.month:
            return f"{calendar.month_name[first.month]} {first.year}"
        return f"{calendar.month_name[first.month]}–{calendar.month_name[last.month]} {first.year}"
    return (
        f"{calendar.month_name[first.month]} {first.year}–"
        f"{calendar.month_name[last.month]} {last.year}"
    )


def inject_global_styles() -> None:
    """Use a predictable light palette with explicit text/background contrast."""
    st.markdown(
        """
        <style>
          .main .block-container {padding-top: 1.8rem; max-width: 1400px;}
          html, body, [data-testid="stAppViewContainer"] {
            background: #FFFFFF !important;
            color: #172033 !important;
          }
          [data-testid="stHeader"] {background: #FFFFFF !important;}
          [data-testid="stSidebar"] {background: #10213B !important;}
          [data-testid="stSidebar"] * {color: #F7FAFF !important;}
          [data-testid="stSidebar"] .stMarkdown,
          [data-testid="stSidebar"] [data-testid="stCaption"],
          [data-testid="stSidebar"] label {color: #F7FAFF !important;}
          [data-testid="stSidebar"] [data-baseweb="select"] * {color: #172033 !important;}
          [data-testid="stSidebar"] button {border-color: #AAB8CC !important;}
          h1, h2, h3, h4, p, label, .stMarkdown, [data-testid="stCaption"] {
            color: #172033;
          }
          div[data-testid="stMetric"] {
            background: #F3F6FC !important;
            border: 1px solid #D5DFEE !important;
            padding: 16px;
            border-radius: 12px;
          }
          div[data-testid="stMetric"] label,
          div[data-testid="stMetric"] [data-testid="stMetricValue"] {
            color: #172033 !important;
          }
          .month-card {
            background: #FFFFFF;
            border: 1px solid #D5DFEE;
            border-radius: 12px;
            padding: 14px;
            min-height: 112px;
            color: #172033 !important;
          }
          .month-card * {color: #172033 !important;}
          [data-testid="stExpander"] summary p {
            white-space: normal !important;
            overflow-wrap: anywhere !important;
          }
          [data-testid="stSidebar"] .stButton > button {
    color: #000000 !important;
    background-color: #FFFFFF !important;
    border: 1px solid #C7D2E2 !important;
}

[data-testid="stSidebar"] .stButton > button p {
    color: #000000 !important;
}

[data-testid="stSidebar"] .stButton > button:hover {
    color: #000000 !important;
    background-color: #E5EDF9 !important;
}
          [data-baseweb="select"] input,
          [data-baseweb="select"] div,
          [data-baseweb="input"] input {
            color: #172033 !important;
          }
          [data-testid="stDataFrame"] {color: #172033 !important;}
        </style>
        """,
        unsafe_allow_html=True,
    )
