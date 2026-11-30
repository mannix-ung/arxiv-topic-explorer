import re

import streamlit as st

from common import label_map, load_papers, load_topics, paper_table

papers = load_papers()
topics = load_topics()
labels = label_map()

st.title("Paper search")

query = st.text_input("Search titles and abstracts", placeholder="e.g. conformal, diffusion, causal forest")
c1, c2 = st.columns(2)
chosen = c1.multiselect("Topics (leave empty for all)", topics["topic"], format_func=labels.get)
start, end = papers["published"].min().date(), papers["published"].max().date()
dates = c2.date_input("Published between", value=(start, end), min_value=start, max_value=end)

results = papers
if query.strip():
    pattern = re.escape(query.strip())
    mask = results["title"].str.contains(pattern, case=False) | results["abstract"].str.contains(pattern, case=False)
    results = results[mask]
if chosen:
    results = results[results["topic"].isin(chosen)]
if isinstance(dates, tuple) and len(dates) == 2:
    results = results[results["published"].dt.date.between(dates[0], dates[1])]

st.write(f"**{len(results):,}** papers found")
if len(results):
    results = results.assign(topic_label=results["topic"].map(labels)).sort_values("published", ascending=False)
    paper_table(results.head(500))
    if len(results) > 500:
        st.caption("Showing the 500 most recent matches. Narrow the search to see others.")

    with st.expander("Read abstracts of the top 20 results"):
        for row in results.head(20).itertuples():
            st.markdown(f"**[{row.title}]({row.link})**  \n{row.published:%d %b %Y} · {row.topic_label}")
            st.write(row.abstract)
