import streamlit as st
from utils.data_utils import platform_file_status

def render():
    st.markdown('<div class="hero-kicker">CONTENT DISCOVERY & INTELLIGENCE</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-title">Content Intelligence</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-subtitle">Explore topics, understand how conversations move, and export evidence-led insights.</div>', unsafe_allow_html=True)
    st.write("")
    st.write("")
    st.subheader("Choose your platform")
    st.caption("Select a platform to open its dedicated intelligence dashboard.")

    x_ready, x_message = platform_file_status("x")
    li_ready, li_message = platform_file_status("linkedin")

    left, right = st.columns(2, gap="large")
    with left:
        with st.container(border=True):
            st.markdown('<div class="platform-mark" style="background:#172b4d;">𝕏</div>', unsafe_allow_html=True)
            st.markdown("### X Intelligence")
            st.caption("Explore conversations, topics and emerging trends from X.")
            
            if st.button("Open X dashboard", type="primary", use_container_width=True, key="open_x"):
                st.session_state.platform = "x"
                st.session_state.page = "dashboard"
                st.session_state.selected_topic_id = None
                st.rerun()
    with right:
        with st.container(border=True):
            st.markdown('<div class="platform-mark" style="background:#0a66c2;">in</div>', unsafe_allow_html=True)
            st.markdown("### LinkedIn Intelligence")
            st.caption("Explore professional conversations, topics and emerging trends.")
            
            if st.button("Open LinkedIn dashboard", use_container_width=True, key="open_linkedin"):
                st.session_state.platform = "linkedin"
                st.session_state.page = "dashboard"
                st.session_state.selected_topic_id = None
                st.rerun()
    st.write("")
    st.caption("You can return here at any time using the platform selector at the top of a dashboard.")
