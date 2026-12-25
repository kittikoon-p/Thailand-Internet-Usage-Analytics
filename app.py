from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components


st.set_page_config(
    page_title="Thailand Internet Usage Analytics",
    page_icon="📊",
    layout="wide",
)

st.markdown(
    """
    <style>
        #MainMenu, footer, header {
            visibility: hidden;
        }

        .block-container {
            max-width: none;
            padding: 0;
        }

        [data-testid="stAppViewContainer"] {
            overflow: hidden;
        }

        iframe {
            display: block;
            width: 100%;
            border: 0;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

html_path = Path(__file__).with_name(
    "thailand_internet_usage_analytics_dashboard.html"
)

if not html_path.exists():
    st.error(f"ไม่พบไฟล์ HTML: {html_path.name}")
else:
    dashboard_html = html_path.read_text(encoding="utf-8")
    components.html(dashboard_html, height=1100, scrolling=True)
