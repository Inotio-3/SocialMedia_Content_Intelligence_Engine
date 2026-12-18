import json
import pandas as pd
from datetime import date

def _clean(value):
    if pd.isna(value):
        return None
    if isinstance(value, (pd.Timestamp, date)):
        return value.isoformat()
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            pass
    return value

def build_export(platform, posts, taxonomy, topic_lookup, selected_start, selected_end):
    scoped = posts[
        (posts["period_date"].dt.date >= selected_start) &
        (posts["period_date"].dt.date <= selected_end)
    ].copy()
    topics = []
    grouped = scoped.groupby(["_topic_key", "topic_display"], dropna=False)
    for (topic_key, topic_name), group in grouped:
        meta = topic_lookup.get(topic_key, {})
        subtopics = []
        if not taxonomy.empty and "_topic_key" in taxonomy.columns:
            rows = taxonomy[(taxonomy["_topic_key"] == topic_key)].drop_duplicates(
                subset=["_topic_key", "_subtopic_key"]
            )
            for _, row in rows.iterrows():
                if not row.get("_subtopic_key"):
                    continue
                subtopics.append({
                    "subtopic_id": _clean(row.get("subtopic")),
                    "name": _clean(row.get("subtopic_name")),
                    "description": _clean(row.get("subtopic_description")),
                    "keywords": _clean(row.get("subtopic_key_words")),
                    "naming_reason": _clean(row.get("subtopic_name_reason")),
                    "naming_evidence": _clean(row.get("subtopic_name_evidence")),
                })
        sample_cols = [c for c in ["post_id", "posted_at", "text", "post_url", "reactions", "comments", "reposts"] if c in group.columns]
        samples = group.sort_values("posted_at").head(5)[sample_cols].to_dict("records")
        topics.append({
            "topic_id": topic_key,
            "topic_name": topic_name,
            "topic_description": _clean(meta.get("topic_description")),
            "topic_name_reason": _clean(meta.get("topic_name_reason")),
            "topic_name_evidence": _clean(meta.get("topic_name_evidence")),
            "post_count": int(len(group)),
            "subtopics": subtopics,
            "representative_posts": [
                {k: _clean(v) for k, v in item.items()} for item in samples
            ],
        })
    return {
        "schema_version": "1.0",
        "platform": platform,
        "date_range": {"start": selected_start.isoformat(), "end": selected_end.isoformat()},
        "generated_for": "Content Intelligence prototype",
        "notes": [
            "Topic counts describe the supplied dataset, not necessarily the full platform conversation.",
            "Engagement metrics are included only when present in the source data.",
            "Taxonomy explanations are reproduced from the supplied taxonomy draft."
        ],
        "topics": topics,
    }

def to_json_bytes(payload):
    return json.dumps(payload, ensure_ascii=False, indent=2, default=str).encode("utf-8")
