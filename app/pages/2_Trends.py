import pandas as pd
import streamlit as st
import altair as alt
from utils import load_data, label_map

st.title("Trends")

# Set up monthly
papers, topics = load_data()
papers = papers[papers["month"] != "2025-11"]
monthly = papers.groupby(["month", "topic_final"]).size().reset_index(name="count")
monthly["Label"] = monthly["topic_final"].map(label_map)

# Share
share = monthly.groupby("month")["count"].transform("sum")
monthly["share"] = monthly["count"] / share

# Handles selection of topics
selected = st.multiselect("Topics", options=monthly["Label"].unique(), default=["Diffusion models", "LLMs", "Reinforcement learning"])
monthly_all = monthly
monthly = monthly[monthly["Label"].isin(selected)]

# Graph monthly trends
chart = alt.Chart(monthly).mark_line().encode(
    x=alt.X("month:T", title="Month"),
    y=alt.Y("share:Q", title="Share of papers", axis=alt.Axis(format="%")),
    color=alt.Color("Label:N", title="Monthly Trends", scale=alt.Scale(scheme="tableau10")),
)

st.altair_chart(chart, use_container_width=True)

# sorted months
sorted_months = sorted(monthly_all["month"].unique())
first3 = sorted_months[:3]
last3 = sorted_months[-3:]

monthly_first3 = monthly_all[monthly_all["month"].isin(first3)]
monthly_last3 = monthly_all[monthly_all["month"].isin(last3)]

# Compare first 3 months with last 3 months
before = monthly_first3.groupby("Label")["share"].mean()
after = monthly_last3.groupby("Label")["share"].mean()
change = after - before

# Show top 5 and bottom 5 changes
rising = (change.nlargest(5) * 100).round(1)
falling = (change.nsmallest(5) * 100).round(1)

col1, col2 = st.columns(2)
col1.subheader("Rising")
col1.dataframe(rising.rename("Change (pp)"))
col2.subheader("Falling")
col2.dataframe(falling.rename("Change (pp)"))

st.caption("Change in share of papers, first 3 vs last 3 months, in percentage points")