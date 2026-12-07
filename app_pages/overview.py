import streamlit as st

from utils.display_utils import month_label


def _select_month(month):
    st.session_state.selected_month = month
    st.session_state.page = "Insights"
    st.session_state.nav_radio = "Insights"


def _sync_selected_month(months):
    selected_year = int(st.session_state.selected_year)
    matching_months = [month for month in months if int(month[:4]) == selected_year]
    if matching_months and st.session_state.get("selected_month") not in matching_months:
        st.session_state.selected_month = matching_months[-1]


def render_overview(df, valid, years, months):
    st.title("Monthly Overview")
    st.write("Choose a month to explore its marketing conversations, insights and trends.")

    st.markdown("### Select a year")
    selected_year = st.selectbox(
        "Year",
        options=years,
        index=years.index(st.session_state.selected_year),
        key="selected_year",
        label_visibility="collapsed",
        on_change=_sync_selected_month,
        args=(months,),
    )

    year_months = [month for month in months if int(month[:4]) == int(selected_year)]
    if not year_months:
        st.info("There are no months available for this year.")
        return

    # If the year changes, keep the selected month valid by choosing the latest month in that year.
    if st.session_state.selected_month not in year_months:
        st.session_state.selected_month = year_months[-1]

    st.markdown("### Select a month")
    month_counts = (
        valid[valid["month"].isin(year_months)]
        .groupby("month")["post_id"]
        .count()
        .sort_index(ascending=False)
    )
    cols_per_row = 4
    month_items = list(month_counts.items())
    for start in range(0, len(month_items), cols_per_row):
        cols = st.columns(cols_per_row)
        for col, (month, count) in zip(cols, month_items[start:start + cols_per_row]):
            with col:
                selected = month == st.session_state.selected_month
                st.markdown(
                    f"<div class='month-card'>"
                    f"<div style='font-size:16px;font-weight:600'>{month_label(month)}</div>"
                    f"<div style='font-size:30px;font-weight:700;margin-top:8px'>{int(count):,}</div>"
                    f"<div style='font-size:13px'>posts</div></div>",
                    unsafe_allow_html=True,
                )
                st.button(
                    "Open month" if not selected else "Selected ✓",
                    key=f"month_{month}",
                    use_container_width=True,
                    on_click=_select_month,
                    args=(month,),
                )

    st.markdown("---")
    a, b, c = st.columns(3)
    a.metric("Total records", f"{len(df):,}")
    b.metric("Main topics", f"{valid['topic'].nunique():,}")
    c.metric("Months covered", f"{valid['month'].nunique():,}")
