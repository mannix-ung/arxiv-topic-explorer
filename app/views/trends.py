import altair as alt
import pandas as pd
import streamlit as st

from common import label_map, load_topics, monthly_shares, share_change

topics = load_topics()
shares = monthly_shares()
labels = label_map()

st.title("Trends")
st.markdown(
    "Each line is a topic's share of that month's papers. Shares are used instead of raw counts "
    "because the number of papers per month swings a lot with conference deadlines."
)

default = topics["topic"].head(6).tolist()
chosen = st.multiselect("Topics", topics["topic"], default=default, format_func=labels.get)
rolling = st.toggle("3-month rolling average", value=False)

if chosen:
    data = shares[chosen].rolling(3).mean() if rolling else shares[chosen]
    long = (
        data.rename(columns=labels)
        .reset_index()
        .melt(id_vars="month", var_name="Topic", value_name="share")
        .dropna()
    )
    chart = (
        alt.Chart(long)
        .mark_line(point=True)
        .encode(
            x=alt.X("month:T", title=None, axis=alt.Axis(format="%b %Y")),
            y=alt.Y("share:Q", title="Share of the month's papers", axis=alt.Axis(format="%")),
            color=alt.Color("Topic:N", legend=alt.Legend(orient="bottom", columns=2)),
            tooltip=["Topic:N", alt.Tooltip("month:T", format="%b %Y", title="Month"), alt.Tooltip("share:Q", format=".1%", title="Share")],
        )
        .properties(height=420)
    )
    st.altair_chart(chart, width="stretch")
    if rolling:
        st.caption("Lines start two months later because the average needs three months.")
else:
    st.info("Pick at least one topic.")

st.subheader("Risers and fallers")
st.markdown("Average share in the first 3 full months compared with the last 3.")
change = share_change().sort_values("change_pp", ascending=False)
table = pd.DataFrame({
    "Topic": change["label"],
    "First 3 months (%)": change["first_3_months"],
    "Last 3 months (%)": change["last_3_months"],
    "Change (pp)": change["change_pp"],
})
st.dataframe(
    table,
    column_config={
        "First 3 months (%)": st.column_config.NumberColumn(format="%.2f"),
        "Last 3 months (%)": st.column_config.NumberColumn(format="%.2f"),
        "Change (pp)": st.column_config.NumberColumn(format="%+.2f"),
    },
    hide_index=True,
)
st.caption("Each topic has only about 20 to 90 papers a month, so single-month spikes are unreliable.")
