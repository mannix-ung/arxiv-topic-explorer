import pandas as pd
import streamlit as st
import altair as alt
import ast
from utils import load_data, label_map

st.title("Topic Explorer")
papers, topics = load_data()

# Drop down
selected = st.selectbox("Topic", options=topics["Topic"].map(label_map), key="topic_select")
topic_number = {v: k for k, v in label_map.items()}[selected]
topic_papers = papers[papers["topic_final"] == topic_number]

# Paper count + top category
st.metric("Papers", len(topic_papers))
st.write(f"**Top category:** {topic_papers['primary_category'].value_counts().idxmax()}")

# Keywords of topic
keywords = topics[topics["Topic"] == topic_number]["Representation"].values[0]
keywords = ast.literal_eval(keywords)
st.write(f"**Representative keywords:** {', '.join(keywords)}")

# Table of papers
recent_papers = topic_papers.sort_values("published", ascending=False)
recent_papers["published"] = pd.to_datetime(recent_papers["published"]).dt.date
column_config = {"Link": st.column_config.LinkColumn("Link", display_text="Open"), "Published": st.column_config.DateColumn("Published", width="small")}
st.dataframe(recent_papers[["published", "link", "title"]].rename(columns={"published": "Published", "link": "Link", "title": "Title"}), use_container_width=True, column_config=column_config, hide_index=True)