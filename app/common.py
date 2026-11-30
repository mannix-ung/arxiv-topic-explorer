"""Data loading and shared calculations for every page."""

from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).parent / "app_data"


def fallback_label(name: str) -> str:
    """Turn a BERTopic name like '23_kernel_gaussian_process_gp' into 'Kernel, gaussian, process'."""
    words = name.split("_")[1:4]
    return ", ".join(words).capitalize()


@st.cache_data
def load_topics() -> pd.DataFrame:
    topics = pd.read_csv(DATA_DIR / "topics.csv")
    labels_path = DATA_DIR / "topic_labels.csv"
    labels = pd.read_csv(labels_path) if labels_path.exists() else pd.DataFrame(columns=["topic", "label"])
    topics = topics.merge(labels, on="topic", how="left")
    topics["label"] = topics["label"].fillna(topics["name"].apply(fallback_label))

    papers = load_papers()
    topics["papers"] = topics["topic"].map(papers["topic"].value_counts()).fillna(0).astype(int)
    return topics.sort_values("papers", ascending=False).reset_index(drop=True)


@st.cache_data
def load_papers() -> pd.DataFrame:
    papers = pd.read_csv(DATA_DIR / "papers.csv.gz", parse_dates=["published"])
    papers["abstract"] = papers["abstract"].fillna("")
    return papers


@st.cache_data
def monthly_shares() -> pd.DataFrame:
    """Share of each month's papers per topic (rows = months, columns = topic ids).

    The first and last months are dropped because they are only partial,
    the same as in topics.ipynb.
    """
    papers = load_papers()
    counts = papers.groupby(["month", "topic"]).size().unstack(fill_value=0).sort_index()
    shares = counts.div(counts.sum(axis=1), axis=0)
    shares = shares.iloc[1:-1]
    shares.index = pd.to_datetime(shares.index)
    return shares


@st.cache_data
def share_change() -> pd.DataFrame:
    """Change in share (percentage points), first 3 full months vs last 3."""
    shares = monthly_shares()
    first = shares.iloc[:3].mean()
    last = shares.iloc[-3:].mean()
    out = pd.DataFrame({
        "topic": shares.columns,
        "first_3_months": first.values * 100,
        "last_3_months": last.values * 100,
    })
    out["change_pp"] = out["last_3_months"] - out["first_3_months"]
    return out.merge(load_topics()[["topic", "label"]], on="topic")


def label_map() -> dict:
    return load_topics().set_index("topic")["label"].to_dict()


def paper_table(papers: pd.DataFrame) -> None:
    """Show papers as a table with clickable arXiv links."""
    columns = ["published", "title", "topic_label", "link"] if "topic_label" in papers else ["published", "title", "link"]
    st.dataframe(
        papers[columns].sort_values("published", ascending=False),
        column_config={
            "published": st.column_config.DateColumn("Date", format="D MMM YYYY"),
            "title": st.column_config.TextColumn("Title", width="large"),
            "topic_label": st.column_config.TextColumn("Topic"),
            "link": st.column_config.LinkColumn("arXiv", display_text="Open"),
        },
        hide_index=True,
    )
