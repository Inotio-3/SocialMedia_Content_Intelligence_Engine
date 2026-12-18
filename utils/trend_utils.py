import pandas as pd

def topic_counts(posts, start_date=None, end_date=None):
    data = posts.copy()
    if start_date is not None:
        data = data[data["period_date"].dt.date >= start_date]
    if end_date is not None:
        data = data[data["period_date"].dt.date <= end_date]
    if data.empty:
        return pd.DataFrame(columns=["_topic_key", "topic_display", "posts"])
    result = (data.groupby(["_topic_key", "topic_display"], dropna=False)
              .size().reset_index(name="posts")
              .sort_values("posts", ascending=False))
    return result

def movement_series(posts, topic_key, start_date, end_date, frequency):
    data = posts[(posts["_topic_key"] == topic_key)].copy()
    data = data[(data["period_date"].dt.date >= start_date) & (data["period_date"].dt.date <= end_date)]
    if data.empty:
        return pd.DataFrame(columns=["period", "posts"])
    freq = {"Daily": "D", "Weekly": "W-MON", "Monthly": "M"}[frequency]
    data["period"] = data["period_date"].dt.to_period(freq).dt.start_time
    return data.groupby("period").size().reset_index(name="posts").sort_values("period")

def available_topics(posts):
    return (posts.groupby(["_topic_key", "topic_display"], dropna=False)
            .size().reset_index(name="posts")
            .sort_values("topic_display"))
