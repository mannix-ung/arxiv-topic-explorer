import altair as alt
import streamlit as st

from common import load_papers, load_topics, monthly_shares, paper_table

papers = load_papers()
topics = load_topics()
shares = monthly_shares()

st.title("Topic explorer")

labels = topics.set_index("topic")["label"]
topic_id = st.selectbox("Topic", topics["topic"], format_func=lambda t: f"{labels[t]} ({topics.set_index('topic').loc[t, 'papers']:,} papers)")
row = topics.set_index("topic").loc[topic_id]
topic_papers = papers[papers["topic"] == topic_id]

c1, c2, c3 = st.columns(3)
c1.metric("Papers", f"{row['papers']:,}")
c2.metric("Share of all papers", f"{row['papers'] / len(papers):.1%}")
c3.metric("Rank by size", f"{topics.index[topics['topic'] == topic_id][0] + 1} of {len(topics)}")

st.markdown(f"**Top keywords:** {row['keywords']}")

st.subheader("Share of each month's papers")
trend = shares[topic_id].rename("share").reset_index().rename(columns={"month": "Month"})
line = (
    alt.Chart(trend)
    .mark_line(point=True)
    .encode(
        x=alt.X("Month:T", title=None, axis=alt.Axis(format="%b %Y")),
        y=alt.Y("share:Q", title="Share", axis=alt.Axis(format="%")),
        tooltip=[alt.Tooltip("Month:T", format="%b %Y"), alt.Tooltip("share:Q", format=".1%", title="Share")],
    )
    .properties(height=280)
)
st.altair_chart(line, width="stretch")
st.caption("First and last months are left out because they are only partial.")

st.subheader("Papers in this topic")
n = st.radio("Show", ["10 random papers", "All papers"], horizontal=True)
if n == "10 random papers":
    sample = topic_papers.sample(n=min(10, len(topic_papers)), random_state=42)
    if st.button("Show different papers"):
        sample = topic_papers.sample(n=min(10, len(topic_papers)))
    paper_table(sample)
else:
    paper_table(topic_papers)
