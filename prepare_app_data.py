"""Make the small data files the Streamlit app reads.

data/ is gitignored, so the app can't use data/papers_with_topics.csv directly
once it's deployed. This script writes slim copies into app/app_data/, which
are committed.

Run it after topics.ipynb:
    python prepare_app_data.py
"""

import ast
from pathlib import Path

import pandas as pd

SRC_PAPERS = Path("data/papers_with_topics.csv")
SRC_TOPICS = Path("data/topic_info_final.csv")
OUT_DIR = Path("app/app_data")
LABELS = OUT_DIR / "topic_labels.csv"

papers = pd.read_csv(SRC_PAPERS)
topics = pd.read_csv(SRC_TOPICS)

# Papers: keep only what the app shows or filters on
published = pd.to_datetime(papers["published"], errors="coerce", utc=True)
slim = pd.DataFrame({
    "id": papers["id"],
    "title": papers["title"].str.replace(r"\s+", " ", regex=True).str.strip(),
    "link": papers["link"],
    "published": published.dt.strftime("%Y-%m-%d"),
    "month": published.dt.strftime("%Y-%m"),
    "primary_category": papers["primary_category"],
    "topic": papers["topic_final"].astype(int),
    "abstract": papers["clean_abstract"] if "clean_abstract" in papers else papers["abstract"],
})

# Topics: id, keyword name and top keywords as a plain "a, b, c" string
topics = topics[topics["Topic"] >= 0]
keywords = topics["Representation"].apply(ast.literal_eval).apply(lambda words: ", ".join(words))
topics_out = pd.DataFrame({"topic": topics["Topic"], "name": topics["Name"], "keywords": keywords})

OUT_DIR.mkdir(parents=True, exist_ok=True)
slim.to_csv(OUT_DIR / "papers.csv.gz", index=False, compression="gzip")
topics_out.to_csv(OUT_DIR / "topics.csv", index=False)

size_mb = (OUT_DIR / "papers.csv.gz").stat().st_size / 1e6
print(f"Wrote {len(slim):,} papers ({size_mb:.1f} MB) and {len(topics_out)} topics to {OUT_DIR}/")

# Short labels are written by hand in topic_labels.csv. List any topic without one,
# with its keywords, so it's easy to fill in.
labelled = set(pd.read_csv(LABELS)["topic"]) if LABELS.exists() else set()
missing = topics_out[~topics_out["topic"].isin(labelled)]
if len(missing):
    print(f"\n{len(missing)} topics have no short label in {LABELS} (the app falls back to keywords):")
    for row in missing.itertuples():
        print(f"  {row.topic}: {row.keywords}")
