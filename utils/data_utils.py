from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]

def platform_paths(platform):
    folder = ROOT / "data" / platform.lower()
    return folder / "posts.csv", folder / "taxonomy_draft.csv"

def platform_file_status(platform):
    posts_path, taxonomy_path = platform_paths(platform)
    if not posts_path.exists():
        return False, f"Add posts.csv to data/{platform}/ to enable this dashboard."
    if not taxonomy_path.exists():
        return False, f"Add taxonomy_draft.csv to data/{platform}/ to enable taxonomy details."
    return True, "Both data files are available."

@st.cache_data(show_spinner=False)
def _read_csv(path_string, modified_time):
    return pd.read_csv(path_string, dtype={"post_id": "string"})

def _read(path):
    return _read_csv(str(path), path.stat().st_mtime)

def _normalise_id(value):
    if pd.isna(value):
        return ""
    try:
        number = float(str(value).strip())
        if number.is_integer():
            return str(int(number))
    except (ValueError, TypeError):
        pass
    return str(value).strip()

def load_platform_data(platform):
    posts_path, taxonomy_path = platform_paths(platform)
    if not posts_path.exists():
        raise FileNotFoundError(f"Missing {posts_path.relative_to(ROOT)}")
    posts = _read(posts_path).copy()
    taxonomy = _read(taxonomy_path).copy() if taxonomy_path.exists() else pd.DataFrame()

    required = {"posted_at", "text"}
    missing = required - set(posts.columns)
    if missing:
        raise ValueError("Posts CSV is missing required column(s): " + ", ".join(sorted(missing)))

    posts["posted_at"] = pd.to_datetime(posts["posted_at"], errors="coerce", utc=True)
    posts = posts.dropna(subset=["posted_at"]).copy()
    posts["period_date"] = posts["posted_at"].dt.tz_convert(None)
    posts["month"] = posts["period_date"].dt.to_period("M").dt.to_timestamp()

    for col in ["reactions", "comments", "reposts", "author_followers"]:
        if col in posts.columns:
            posts[col] = pd.to_numeric(posts[col], errors="coerce")

    if "topic_id" in posts.columns:
        posts["_topic_key"] = posts["topic_id"].map(_normalise_id)
    else:
        posts["_topic_key"] = ""
    if "subtopic_id" in posts.columns:
        posts["_subtopic_key"] = posts["subtopic_id"].map(_normalise_id)
    else:
        posts["_subtopic_key"] = ""

    if "topic" not in posts.columns:
        posts["topic"] = posts["_topic_key"].replace("", "Unassigned topic")
    posts["topic"] = posts["topic"].fillna("Unassigned topic").astype(str)

    taxonomy = taxonomy.copy()
    if not taxonomy.empty:
        if "topic" in taxonomy.columns:
            taxonomy["_topic_key"] = taxonomy["topic"].map(_normalise_id)
        else:
            taxonomy["_topic_key"] = ""
        if "subtopic" in taxonomy.columns:
            taxonomy["_subtopic_key"] = taxonomy["subtopic"].map(_normalise_id)
        else:
            taxonomy["_subtopic_key"] = ""

    topic_lookup = {}
    subtopic_lookup = {}
    if not taxonomy.empty:
        for _, row in taxonomy.iterrows():
            tkey = row.get("_topic_key", "")
            if tkey and tkey not in topic_lookup:
                topic_lookup[tkey] = row.to_dict()
            skey = (tkey, row.get("_subtopic_key", ""))
            if tkey and skey[1] and skey not in subtopic_lookup:
                subtopic_lookup[skey] = row.to_dict()

    # Prefer the taxonomy's human-readable topic name where one exists.
    if topic_lookup:
        def taxonomy_topic_name(row):
            item = topic_lookup.get(row["_topic_key"], {})
            name = item.get("topic_name")
            return name if pd.notna(name) and str(name).strip() else row["topic"]
        posts["topic_display"] = posts.apply(taxonomy_topic_name, axis=1)
    else:
        posts["topic_display"] = posts["topic"]

    # Preserve source topic text when taxonomy names are unavailable.
    posts["topic_display"] = posts["topic_display"].fillna(posts["topic"]).astype(str)

    return posts, taxonomy, topic_lookup, subtopic_lookup

def date_bounds(posts):
    if posts.empty:
        today = pd.Timestamp.today().date()
        return today, today
    return posts["period_date"].min().date(), posts["period_date"].max().date()
