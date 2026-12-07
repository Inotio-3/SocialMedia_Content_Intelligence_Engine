import html
import pandas as pd
import plotly.express as px
import streamlit as st

from utils.data_utils import ENGAGEMENT
from utils.display_utils import month_label


def render_insights(valid: pd.DataFrame, month: str):
    month_df = valid[valid["month"] == month].copy()
    st.title(f"Insights — {month_label(month, include_year=True)}")
    st.caption("Monthly analysis for the selected month.")
    if month_df.empty:
        st.warning("There are no dated records for this month.")
        return

    post_count = month_df["post_id"].nunique()
    topic_counts = month_df.groupby("topic")["post_id"].nunique().sort_values(ascending=False)
    total_for_share = int(topic_counts.sum())
    top_topics = topic_counts.head(5)

    m1, m2, m3 = st.columns(3)
    m1.metric("Posts this month", f"{post_count:,}")
    m2.metric("Topics discussed", f"{month_df['topic'].nunique():,}")
    top_topic = str(top_topics.index[0]) if len(top_topics) else "—"
    m3.markdown(
        "<div class='month-card' style='min-height:100px'>"
        "<div style='font-size:14px;color:#52627c'>Top topic</div>"
        f"<div style='font-size:20px;font-weight:700;overflow-wrap:anywhere;margin-top:8px'>{html.escape(top_topic)}</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    left, right = st.columns(2)
    with left:
        st.subheader("Topic breakdown")
        breakdown = topic_counts.rename("Posts").reset_index()
        breakdown["Percentage (%)"] = (
            breakdown["Posts"] / max(total_for_share, 1) * 100
        ).round(1)
        st.dataframe(
            breakdown,
            use_container_width=True,
            hide_index=True,
            column_config={"topic": st.column_config.TextColumn("Topic", width="large")},
        )
    with right:
        st.subheader("Topic share")
        if not topic_counts.empty:
            pie = topic_counts.rename_axis("Topic").reset_index(name="Posts")
            fig = px.pie(pie, names="Topic", values="Posts", hole=0.55)
            fig.update_layout(
                template="plotly_white",
                margin=dict(t=10, b=10, l=10, r=10),
                legend_title="",
                font=dict(color="#172033"),
            )
            st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top 5 topics and subtopics")
    if top_topics.empty:
        st.info("No topic assignments are available for this month.")
    else:
        for rank, (topic, count) in enumerate(top_topics.items(), start=1):
            topic_rows = month_df[month_df["topic"] == topic]
            subs = topic_rows.groupby("subtopic")["post_id"].nunique().sort_values(ascending=False)
            share = count / max(total_for_share, 1) * 100
            with st.expander(
                f"{rank}. {topic} — {count:,} posts ({share:.1f}%)",
                expanded=(rank == 1),
            ):
                st.write("Subtopics")
                if subs.empty:
                    st.write("No subtopic labels available.")
                else:
                    st.dataframe(
                        subs.rename("Posts").reset_index(),
                        use_container_width=True,
                        hide_index=True,
                        column_config={"subtopic": st.column_config.TextColumn("Subtopic", width="large")},
                    )

    st.subheader("Engagement across the top 5 topics")
    engagement_rows = []
    for topic in top_topics.index:
        subset = month_df[month_df["topic"] == topic]
        record = {"Topic": topic, "Posts": subset["post_id"].nunique()}
        for metric in ENGAGEMENT:
            record[metric.title()] = subset[metric].sum(min_count=1)
        engagement_rows.append(record)

    if engagement_rows:
        engagement = pd.DataFrame(engagement_rows)
        engagement["Total reported engagement"] = engagement[
            [metric.title() for metric in ENGAGEMENT]
        ].sum(axis=1, min_count=1)
        engagement["Average reported engagement per post"] = (
            engagement["Total reported engagement"]
            / engagement["Posts"].replace(0, pd.NA)
        )

        chart = engagement.melt(
            id_vars=["Topic"],
            value_vars=[metric.title() for metric in ENGAGEMENT],
            var_name="Engagement type",
            value_name="Count",
        )
        fig = px.bar(
            chart,
            x="Count",
            y="Topic",
            color="Engagement type",
            orientation="h",
            barmode="group",
            category_orders={"Topic": list(top_topics.index)[::-1]},
        )
        fig.update_layout(
            template="plotly_white",
            font=dict(color="#172033"),
            margin=dict(t=20, b=20, l=20, r=20),
            xaxis_title="Engagement count",
            yaxis_title="",
            legend_title="",
            yaxis=dict(automargin=True),
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(engagement, use_container_width=True, hide_index=True)
        st.caption("Engagement sums use reported reactions, comments and reposts.")
