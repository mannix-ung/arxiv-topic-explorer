import pandas as pd
import streamlit as st
import altair as alt
from utils import load_data, label_map

papers, topics = load_data()

st.title("arXiv Topic Explorer")

# Metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Papers", len(papers))
col2.metric("Topics", len(topics))
col3.metric("Months", papers["month"].nunique())
col4.metric("Top category", papers["primary_category"].value_counts().idxmax())

# Set up topics
papers_per_topic = papers.groupby("topic_final").size().reset_index(name="count")
papers_per_topic = papers_per_topic.merge(topics[["Topic", "Name"]], left_on="topic_final", right_on="Topic")
papers_per_topic["Label"] = papers_per_topic["topic_final"].map(label_map)

# Graph topics
chart = alt.Chart(papers_per_topic).mark_bar().encode(
    x=alt.X("count:Q", title="Papers"),
    y=alt.Y("Label:N", sort="-x", title=None, axis=alt.Axis(labelLimit=300)),
)
st.altair_chart(chart, use_container_width=True)