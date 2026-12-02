import pandas as pd
import streamlit as st
from utils import load_data, label_map

st.title("Paper Search")
papers, topics = load_data()

query = st.text_input("Search for papers by title", placeholder="Enter title...")

if query:
    # Filter papers by title
    filtered_papers = papers[papers["title"].str.contains(query, case=False, na=False)].copy().sort_values("published", ascending=False)
    filtered_papers["topic"] = filtered_papers["topic_final"].map(label_map)

    if not filtered_papers.empty:
        # Table of papers
        filtered_papers["published"] = pd.to_datetime(filtered_papers["published"]).dt.date
        column_config = {"Link": st.column_config.LinkColumn("Link", display_text="Open"), "Published": st.column_config.DateColumn("Published", width="small",)}
        st.write(f"{len(filtered_papers)} papers found")
        st.dataframe(filtered_papers[["published", "link","topic","title"]].rename(columns={"published": "Published", "link": "Link","topic": "Topic", "title": "Title"}), use_container_width=True, column_config=column_config, hide_index=True)
    else:
        st.write("No papers found matching the query.")