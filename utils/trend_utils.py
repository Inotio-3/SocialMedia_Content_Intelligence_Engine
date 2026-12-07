import pandas as pd


def build_monthly_topic_pivot(valid: pd.DataFrame):
    """Create a complete monthly index and topic post-count table."""
    monthly = (
        valid.groupby(["month", "topic"])["post_id"]
        .nunique()
        .rename("Posts")
        .reset_index()
    )
    month_index = pd.period_range(
        valid["posted_at"].min().tz_localize(None).to_period("M"),
        valid["posted_at"].max().tz_localize(None).to_period("M"),
        freq="M",
    ).strftime("%Y-%m")
    topic_names = sorted(valid["topic"].unique())
    pivot = monthly.pivot(index="month", columns="topic", values="Posts").reindex(month_index)
    pivot = pivot.reindex(columns=topic_names).fillna(0)
    return month_index, topic_names, pivot


def classify_recent_topics(pivot, month_index, topic_names, threshold, min_baseline):
    """Compare the latest three months with the three months before them."""
    if len(month_index) < 6:
        return None, [], []

    previous_months = list(month_index[-6:-3])
    recent_months = list(month_index[-3:])
    rows = []
    for topic in topic_names:
        previous_avg = float(pivot.loc[previous_months, topic].mean())
        recent_values = pivot.loc[recent_months, topic]
        recent_avg = float(recent_values.mean())

        if previous_avg == 0:
            pct = None
            status = "Newly observed" if recent_avg > 0 else "No recent activity"
        else:
            pct = (recent_avg - previous_avg) / previous_avg * 100
            if (
                previous_avg < min_baseline
                and recent_avg >= max(3, previous_avg * 1.5)
                and (recent_values > 0).sum() >= 2
            ):
                status = "Emerging"
            elif previous_avg >= min_baseline and pct >= threshold:
                status = "Rising"
            elif previous_avg >= min_baseline and pct <= -threshold:
                status = "Declining"
            else:
                status = "Stable"

        rows.append({
            "Topic": topic,
            "Previous 3-month avg": round(previous_avg, 1),
            "Recent 3-month avg": round(recent_avg, 1),
            "Change (%)": None if pct is None else round(pct, 1),
            "Status": status,
        })

    results = pd.DataFrame(rows)
    results = results.sort_values(
        ["Status", "Recent 3-month avg"], ascending=[True, False]
    )
    return results, previous_months, recent_months
