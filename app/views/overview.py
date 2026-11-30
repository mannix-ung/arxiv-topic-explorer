import altair as alt
import streamlit as st

from common import load_papers, load_topics, share_change

papers = load_papers()
topics = load_topics()

st.title("arXiv Topic Explorer")
st.markdown(
    "What are statistical machine learning researchers working on, and how is it changing? "
    "This app explores a year of arXiv `stat.ML` papers grouped into research topics with BERTopic."
)

c1, c2, c3 = st.columns([1, 1, 2])
c1.metric("Papers", f"{len(papers):,}")
c2.metric("Topics", len(topics))
c3.metric("Date range", f"{papers['published'].min():%b %Y} to {papers['published'].max():%b %Y}")

st.subheader("Topic sizes")
bars = (
    alt.Chart(topics)
    .mark_bar()
    .encode(
        x=alt.X("papers:Q", title="Papers"),
        y=alt.Y("label:N", sort="-x", title=None, axis=alt.Axis(labelLimit=300)),
        tooltip=[alt.Tooltip("label:N", title="Topic"), alt.Tooltip("papers:Q", title="Papers"), "keywords:N"],
    )
    .properties(height=alt.Step(20))
)
st.altair_chart(bars, width="stretch")

st.subheader("Key findings")
change = share_change().sort_values("change_pp")
top = topics.iloc[0]
riser = change.iloc[-1]
faller = change.iloc[0]
st.markdown(
    f"""
- **{len(topics)} research topics** cover all {len(papers):,} papers. The biggest is
  **{top['label']}** ({top['papers']:,} papers).
- **{riser['label']}** grew the most: from {riser['first_3_months']:.1f}% to {riser['last_3_months']:.1f}%
  of each month's papers ({riser['change_pp']:+.2f} percentage points, first 3 full months vs last 3).
- **{faller['label']}** shrank the most ({faller['change_pp']:+.2f} percentage points).
- **Most other topics were fairly stable**, moving by around ±1 percentage point.
- **Causal discovery and causal treatment effects stayed separate topics** in every model version,
  suggesting they are genuinely different research areas.
"""
)
st.caption("Use the sidebar to explore a single topic, compare trends or search the papers.")
