import pandas as pd
import streamlit as st

REQUIRED = [
    "post_id", "posted_at", "author", "author_followers", "text",
    "reactions", "comments", "reposts", "topic_id", "topic",
    "subtopic_id", "subtopic",
]
ENGAGEMENT = ["reactions", "comments", "reposts"]


@st.cache_data
def load_data(path: str, modified: float) -> pd.DataFrame:
    """Load the local CSV while preserving large identifiers as text."""
    df = pd.read_csv(
        path,
        dtype={"post_id": "string", "topic_id": "string", "subtopic_id": "string"},
    )
    df.columns = [column.strip() for column in df.columns]
    missing = [column for column in REQUIRED if column not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))

    df["posted_at"] = pd.to_datetime(df["posted_at"], errors="coerce", utc=True)
    for column in ENGAGEMENT + ["author_followers"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    df["month"] = df["posted_at"].dt.strftime("%Y-%m").astype("string")
    df["topic"] = df["topic"].fillna("Unassigned").astype(str)
    df["subtopic"] = df["subtopic"].fillna("Unspecified").astype(str)
    return df


def validate_data(df: pd.DataFrame) -> pd.DataFrame:
    """Return records with usable publication dates."""
    return df.dropna(subset=["posted_at", "month"]).copy()
