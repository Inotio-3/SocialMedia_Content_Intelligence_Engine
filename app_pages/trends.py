import plotly.express as px
import streamlit as st

from utils.display_utils import month_label, month_range_label
from utils.trend_utils import build_monthly_topic_pivot, classify_recent_topics


def render_trends(valid):
    st.title("Topic Trends")
    st.slider(
        "Provisional change threshold (%)",
        min_value=10,
        max_value=100,
        value=30,
        step=5,
        key="threshold",
    )
    threshold = st.session_state.threshold
    min_baseline = st.number_input(
        "Minimum previous-period average for Rising/Declining",
        min_value=1.0,
        value=5.0,
        step=1.0,
    )

    month_index, topic_names, pivot = build_monthly_topic_pivot(valid)

    st.subheader("Topic movement")
    chosen_topics = st.multiselect(
        "Select topics to compare",
        topic_names,
        default=topic_names[:min(6, len(topic_names))],
        help="Choose the topics you want to see on the historical movement chart.",
    )
    if chosen_topics:
        chart_data = pivot[chosen_topics].reset_index(names="Month")
        chart_data["Month label"] = chart_data["Month"].map(
            lambda value: month_label(value, include_year=True)
        )
        fig = px.line(
            chart_data,
            x="Month label",
            y=chosen_topics,
            markers=True,
        )
        fig.update_layout(
            template="plotly_white",
            font=dict(color="#172033"),
            legend_title="Topic",
            xaxis_title="Month",
            yaxis_title="Posts",
            xaxis=dict(tickangle=-45),
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Choose at least one topic to display the trend chart.")

    st.subheader("Recent topic classifications")
    results, previous_months, recent_months = classify_recent_topics(
        pivot, month_index, topic_names, threshold, min_baseline
    )
    if results is not None:
        previous_label = month_range_label(previous_months)
        recent_label = month_range_label(recent_months)
        st.caption(
            "See which topics are gaining attention, losing attention or maintaining "
            f"a similar level of discussion. Classifications compare {previous_label} "
            f"with {recent_label}."
        )
        st.dataframe(results, use_container_width=True, hide_index=True)
        rising, declining, emerging, stable = st.tabs(
            ["Rising", "Declining", "Emerging", "Stable"]
        )
        for tab, status in [
            (rising, "Rising"),
            (declining, "Declining"),
            (emerging, "Emerging"),
            (stable, "Stable"),
        ]:
            with tab:
                subset = results[results["Status"] == status]
                if subset.empty:
                    st.write("No topics currently meet this classification.")
                else:
                    st.dataframe(subset, use_container_width=True, hide_index=True)
    else:
        st.info("At least six months of data are needed for the proposed three-month versus three-month comparison.")
