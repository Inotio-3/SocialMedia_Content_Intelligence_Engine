import pandas as pd

def get_topic_taxonomy(topic_key, topic_lookup):
    return topic_lookup.get(topic_key, {})

def get_subtopic_rows(topic_key, taxonomy):
    if taxonomy.empty or "_topic_key" not in taxonomy.columns:
        return pd.DataFrame()
    rows = taxonomy[taxonomy["_topic_key"] == topic_key].copy()
    if "_subtopic_key" in rows.columns:
        rows = rows[rows["_subtopic_key"] != ""]
    return rows.drop_duplicates(subset=["_topic_key", "_subtopic_key"])

def matching_summary(posts, taxonomy):
    # Internal diagnostic only. Deliberately not shown in the dashboard.
    if taxonomy.empty or "_topic_key" not in taxonomy.columns or "_subtopic_key" not in taxonomy.columns:
        return {"checked": False, "unmatched_posts": None}
    valid = set(zip(taxonomy["_topic_key"], taxonomy["_subtopic_key"]))
    mask = posts["_subtopic_key"] != ""
    unmatched = posts.loc[mask].apply(
        lambda row: (row["_topic_key"], row["_subtopic_key"]) not in valid, axis=1
    )
    return {"checked": True, "unmatched_posts": int(unmatched.sum())}
