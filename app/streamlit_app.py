"""arXiv Topic Explorer: Streamlit app.

Run locally from the repo root:
    streamlit run app/streamlit_app.py
"""

import streamlit as st

from common import DATA_DIR

st.set_page_config(page_title="arXiv Topic Explorer", page_icon="📚", layout="wide")

if not (DATA_DIR / "papers.csv.gz").exists() or not (DATA_DIR / "topics.csv").exists():
    st.error("App data not found. Run `python prepare_app_data.py` from the repo root first.")
    st.stop()

pages = [
    st.Page("views/overview.py", title="Overview", icon="🏠", default=True),
    st.Page("views/topic_explorer.py", title="Topic explorer", icon="🔎"),
    st.Page("views/trends.py", title="Trends", icon="📈"),
    st.Page("views/paper_search.py", title="Paper search", icon="📄"),
    st.Page("views/about.py", title="About and method", icon="ℹ️"),
]

st.navigation(pages).run()
