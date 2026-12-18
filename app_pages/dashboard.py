import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import timedelta

from utils.data_utils import load_platform_data, date_bounds
from utils.trend_utils import topic_counts, movement_series, available_topics
from utils.taxonomy_utils import get_topic_taxonomy, get_subtopic_rows, matching_summary
from utils.display_utils import readable_date_range, safe_text
from utils.export_utils import build_export, to_json_bytes

PALETTE = ["#286F9B", "#D17A36", "#3D8C78", "#8064A2", "#C15D68",
           "#5A83C5", "#9A8540", "#4E8790", "#A65F91", "#65758B",
           "#B36B42", "#557C46", "#7B6CBA", "#B45F5F", "#3D789D"]

def _topic_id_display(key):
    return key if key else "Unassigned"

def _make_bubble_chart(counts, selected_key=None):
    if counts.empty:
        fig = go.Figure()
        fig.update_layout(title="Topic Explorer", annotations=[dict(
            text="No posts in the selected date range", x=.5, y=.5, showarrow=False
        )], height=430)
        return fig


    counts = counts.head(24).copy().reset_index(drop=True)
    n = len(counts)

    # Spread bubbles out more evenly.
    golden = 2.399963229728653
    xs, ys = [], []

    for i in range(n):
        radius = 0.85 * (i ** 0.5)
        angle = i * golden
        xs.append(radius * __import__("math").cos(angle))
        ys.append(radius * __import__("math").sin(angle))

    max_count = max(int(counts["posts"].max()), 1)
    sizes = [25 + 75 * (int(v) / max_count) ** 0.5 for v in counts["posts"]]

    # Keep the existing colour palette.
    colors = [PALETTE[i % len(PALETTE)] for i in range(n)]

    line_colors = [
        "#172554" if k == selected_key else "#FFFFFF"
        for k in counts["_topic_key"]
    ]
    line_widths = [
        4 if k == selected_key else 1.5
        for k in counts["_topic_key"]
    ]

    fig = go.Figure(go.Scatter(
        x=xs,
        y=ys,
        mode="markers",
        marker=dict(
            size=sizes,
            color=colors,
            opacity=.94,
            line=dict(color=line_colors, width=line_widths),
            sizemode="diameter",
        ),
        customdata=list(zip(
            counts["_topic_key"],
            counts["topic_display"],
            counts["posts"]
        )),
        hovertemplate=(
            "<b>%{customdata[1]}</b>"
            "<br>Posts: %{customdata[2]}"
            "<extra>Click to investigate</extra>"
        ),
    ))

    fig.update_layout(
        title=dict(text="Topic Explorer", x=.02, xanchor="left"),
        height=490, margin=dict(l=10, r=10, t=70, b=10),
        showlegend=False, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(visible=False, showgrid=False, zeroline=False, title=None),
        yaxis=dict(visible=False, showgrid=False, zeroline=False, title=None, scaleanchor="x", scaleratio=1),
        clickmode="event+select",
    )
    return fig


def _movement_chart(posts, topic_keys, topic_labels, start, end, frequency):
    fig = go.Figure()
    has_data = False

    for i, topic_key in enumerate(topic_keys):
        series = movement_series(posts, topic_key, start, end, frequency)

        if not series.empty:
            has_data = True
            color = PALETTE[i % len(PALETTE)]

            fig.add_trace(go.Scatter(
                x=series["period"],
                y=series["posts"],
                mode="lines+markers",
                name=topic_labels.get(topic_key, str(topic_key)),
                line=dict(width=3, color=color),
                marker=dict(size=8, color=color),
                hovertemplate="%{x|%d %b %Y}<br><b>%{y}</b> posts<extra></extra>",
            ))

    if not has_data:
        fig.add_annotation(
            text="No activity for the selected topics in this period.",
            x=.5, y=.5, xref="paper", yref="paper", showarrow=False
        )

    fig.update_layout(
        title="Topic Movement",
        height=490,
        margin=dict(l=10, r=10, t=60, b=35),
        xaxis_title="Date",
        yaxis_title="Number of posts",
        hovermode="x unified",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#475569"),
        legend=dict(title="Topics"),
    )

    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(rangemode="tozero", gridcolor="rgba(120,130,150,.18)")

    return fig


def _show_investigation(topic_key, topic_name, posts, taxonomy, topic_lookup):
    @st.dialog(f"Topic investigation: {topic_name}", width="large")
    def dialog():
        meta = get_topic_taxonomy(topic_key, topic_lookup)
        topic_posts = posts[posts["_topic_key"] == topic_key].copy()
        st.caption(f"{len(topic_posts):,} posts in this topic in the full loaded dataset.")
        description = safe_text(meta.get("topic_description"), "No topic description was supplied in the taxonomy draft.")
        st.markdown("#### About this topic")
        st.write(description)

        reason = safe_text(meta.get("topic_name_reason"), "")
        evidence = safe_text(meta.get("topic_name_evidence"), "")
        if reason or evidence:
            st.markdown("#### Why this topic name?")
            if reason:
                st.write(reason)
            if evidence:
                st.caption("Evidence supplied by the taxonomy draft")
                st.write(evidence)
        else:
            st.info("No naming rationale or evidence was supplied for this topic.")

        st.markdown("#### Subtopics and themes")
        subrows = get_subtopic_rows(topic_key, taxonomy)
        if subrows.empty:
            st.caption("No matching subtopic details are available.")
        else:
            for _, row in subrows.iterrows():
                name = safe_text(row.get("subtopic_name"), "Unnamed subtopic")
                desc = safe_text(row.get("subtopic_description"), "")
                with st.expander(name, expanded=False):
                    if desc:
                        st.write(desc)
                    keywords = safe_text(row.get("subtopic_key_words"), "")
                    if keywords:
                        st.caption("Keywords: " + keywords)
                    sub_reason = safe_text(row.get("subtopic_name_reason"), "")
                    sub_evidence = safe_text(row.get("subtopic_name_evidence"), "")
                    if sub_reason:
                        st.caption("Naming rationale: " + sub_reason)
                    if sub_evidence:
                        st.caption("Naming evidence: " + sub_evidence)

        st.markdown("#### Representative posts")
        columns = ["text"]
        if "post_url" in topic_posts.columns:
            columns.append("post_url")
        else:
            columns.append("_url_placeholder")
            topic_posts["_url_placeholder"] = "dummy_url.com"
        if "post_id" in topic_posts.columns:
            columns.insert(0, "post_id")
        sample = topic_posts.sort_values("posted_at", ascending=False).head(8)[columns].copy()
        sample = sample.rename(columns={"text": "Sample post", "post_url": "Post URL",
                                        "_url_placeholder": "Post URL", "post_id": "Post ID"})
        st.dataframe(sample, use_container_width=True, hide_index=True, column_config={
            "Post URL": st.column_config.LinkColumn("Post URL", display_text="Open post")
        } if "post_url" in topic_posts.columns else None)
       
    dialog()

def _show_export(platform, posts, taxonomy, topic_lookup, start, end):
    @st.dialog("Export intelligence", width="large")
    def dialog():
        st.write("Prepare a structured JSON file containing topic descriptions, taxonomy evidence, topic counts and representative posts for the selected date range.")
        payload = build_export(platform, posts, taxonomy, topic_lookup, start, end)
        json_bytes = to_json_bytes(payload)
        st.metric("Topics included", len(payload["topics"]))
        st.caption(f"Platform: {platform.upper()} · Coverage: {readable_date_range(start, end)}")
        with st.expander("Preview export structure"):
            st.json(payload, expanded=False)
        st.download_button(
            "Download JSON",
            data=json_bytes,
            file_name=f"{platform}_content_intelligence.json",
            mime="application/json",
            type="primary",
            use_container_width=True,
        )
    dialog()

def render(platform):
    try:
        posts, taxonomy, topic_lookup, subtopic_lookup = load_platform_data(platform)
    except Exception as exc:
        st.error(f"Could not load the {platform.upper()} data: {exc}")
        st.info(f"Check that data/{platform}/posts.csv and data/{platform}/taxonomy_draft.csv are present and correctly formatted.")
        if st.button("Back to platform selection"):
            st.session_state.page = "landing"
            st.rerun()
        return

    if posts.empty:
        st.warning("No usable posts were found in the posts file.")
        return

    start_all, end_all = date_bounds(posts)
    title_col, actions_col = st.columns([5, 2])
    with title_col:
        st.caption(f"CONTENT INTELLIGENCE  /  {platform.upper()}")
        st.title(f"{platform.upper()} Overview")
        st.caption("Explore the topics shaping conversations across your selected period.")
    with actions_col:
        st.write("")
        if st.button("← Change platform", use_container_width=True):
            st.session_state.page = "landing"
            st.rerun()
        if st.button("Export Intelligence", type="primary", use_container_width=True):
            st.session_state.open_export = True

    # Full, untruncated coverage range.
    st.markdown("**Date coverage**")
    st.markdown(
        f'<div style="font-size:clamp(.9rem,1.35vw,1.08rem);font-weight:650;white-space:normal;overflow-wrap:anywhere;">'
        f'{readable_date_range(start_all, end_all)}</div>',
        unsafe_allow_html=True,
    )
    st.write("")

    total_posts = len(posts)
    total_topics = posts["_topic_key"].replace("", pd.NA).nunique()
    total_subtopics = posts["_subtopic_key"].replace("", pd.NA).nunique()
    metric_cols = st.columns(3)
    metric_cols[0].metric("Total posts", f"{total_posts:,}")
    metric_cols[1].metric("Topics", f"{total_topics:,}")
    metric_cols[2].metric("Subtopics", f"{total_subtopics:,}")

    if st.session_state.pop("open_export", False):
        _show_export(platform, posts, taxonomy, topic_lookup, start_all, end_all)

    st.divider()
    st.subheader("Explore topics and movement")
    st.caption("Choose a date range to update both visualisations. Select a bubble to focus the movement chart and open its investigation.")

    # Date controls beside the bubble chart, rather than above it.
    explorer_col, movement_col = st.columns([1.08, 1], gap="large")
    with explorer_col:
        chart_col, filter_col = st.columns([3.4, 1], gap="small")
        with filter_col:
            
            st.markdown("**Date range**")

            start = st.date_input(
                "Start date",
                value=start_all,
                min_value=start_all,
                max_value=end_all,
                key=f"{platform}_start_date",
            )

            end = st.date_input(
                "End date",
                value=end_all,
                min_value=start_all,
                max_value=end_all,
                key=f"{platform}_end_date",
            )

            if end < start:
                st.warning("End date cannot be earlier than start date.")
                end = start

            st.caption("Both charts update together.")

        with chart_col:
            counts = topic_counts(posts, start, end)
            selected_key = st.session_state.get("selected_topic_id")
            fig = _make_bubble_chart(counts, selected_key)
            st.caption("Bubble size represents post volume. Select a bubble to investigate.")
            event = st.plotly_chart(
                fig, use_container_width=True, key=f"{platform}_bubble_chart",
                on_select="rerun", selection_mode="points",
            )
            points = getattr(getattr(event, "selection", None), "points", []) if event else []
            if points:
                custom = points[-1].get("customdata")
                if custom:
                    new_key = str(custom[0])
                    if new_key != st.session_state.get("selected_topic_id"):
                        st.session_state.selected_topic_id = new_key
                        st.session_state.selected_topic_name = str(custom[1])
                        st.session_state.open_investigation = True
                        st.rerun()
        if st.session_state.get("selected_topic_id") and not counts.empty:
            selected_rows = counts[counts["_topic_key"] == st.session_state.selected_topic_id]
            if not selected_rows.empty:
                selected_count = int(selected_rows.iloc[0]["posts"])
                st.caption(f"Selected: **{st.session_state.get('selected_topic_name', selected_rows.iloc[0]['topic_display'])}** · {selected_count:,} posts")
                if st.button("Open topic investigation", key=f"{platform}_open_topic"):
                    st.session_state.open_investigation = True

    with movement_col:
        st.markdown("**Topic Movement**")
        topic_options = available_topics(posts)
        key_to_label = {
            row["_topic_key"]: str(row["topic_display"])
            for _, row in topic_options.iterrows()
        }
        
        current_key = st.session_state.get("selected_topic_id")

        if current_key not in key_to_label:
            current_key = topic_options.iloc[0]["_topic_key"] if not topic_options.empty else ""

        labels = list(key_to_label.keys())

        if labels:
            default_topics = [current_key] if current_key in labels else [labels[0]]

            chosen_keys = st.multiselect(
                "Select topics",
                options=labels,
                default=default_topics,
                format_func=lambda key: key_to_label.get(key, key),
                key=f"{platform}_movement_topics",
            )

            if chosen_keys:
                st.session_state.selected_topic_id = chosen_keys[0]
                st.session_state.selected_topic_name = key_to_label.get(
                    chosen_keys[0], chosen_keys[0]
                )

            frequency = st.selectbox(
                "Time grouping",
                ["Weekly", "Monthly", "Daily"],
                index=1,
                key=f"{platform}_frequency",
            )

            movement_fig = _movement_chart(
                posts,
                chosen_keys,
                key_to_label,
                start,
                end,
                frequency,
            )

            st.plotly_chart(
                movement_fig,
                use_container_width=True,
                key=f"{platform}_movement_chart",
            )

        else:
            st.info("No topics are available for the selected dataset.")

    if st.session_state.pop("open_investigation", False):
        key = st.session_state.get("selected_topic_id")
        name = st.session_state.get("selected_topic_name", "Selected topic")
        if key:
            _show_investigation(key, name, posts, taxonomy, topic_lookup)

    st.caption("Bubble positions are for visual arrangement only; they do not indicate semantic similarity. Bubble size represents post volume in the selected date range.")
