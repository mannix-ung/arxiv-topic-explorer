import streamlit as st
from utils import load_data

papers, topics = load_data()

st.title("About")
st.markdown(f"""
This app is a topic explorer for {len(papers):,} arXiv papers (Dec 2025 to Nov 2026), grouped into 32 topics using BERTopic.
It lets you explore topics, see how they trend over time, and search for papers by title.

**How it was built:** I collected the papers from the arXiv API, pre-processed the abstracts, clustered them into topics with BERTopic, then analysed the results with pandas and built the app in Streamlit.

**Code:** [GitHub](https://github.com/mannix-ung/arxiv-topic-explorer)
""")