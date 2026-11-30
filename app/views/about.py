import pandas as pd
import streamlit as st

st.title("About and method")

st.markdown(
    """
This app is built on the [arXiv Topic Explorer](https://github.com/mannix-ung/arxiv-topic-explorer) analysis:
every paper listed in arXiv's `stat.ML` category (including cross-lists) from 26 Nov 2025 to 24 Nov 2026.

### Pipeline
1. **Collect:** `fetch_arxiv.py` pulls papers from the arXiv API, with rate-limit retries and de-duplication.
2. **Clean:** inline LaTeX maths, line breaks and extra spaces are removed. Each paper's text is *title + cleaned abstract*.
3. **Embed:** `all-MiniLM-L6-v2` turns each paper into a 384-number vector.
4. **Topic model:** BERTopic. UMAP reduces the embeddings to 5 dimensions, HDBSCAN finds dense clusters,
   and c-TF-IDF picks keywords for each topic.
5. **Tune:** one change at a time (table below). Topic quality was checked by reading random samples of titles.
6. **Topics over time:** papers per month per topic, converted to shares of each month's total.
"""
)

st.subheader("Tuning")
st.dataframe(
    pd.DataFrame({
        "Version": ["Original", "+ stop words", "+ min_topic_size=30", "+ reduce_outliers"],
        "Topics": [97, 97, 32, 32],
        "Outliers": ["2,898 (38.0%)", "2,898 (38.0%)", "2,708 (35.5%)", "0 (0%)"],
    }),
    hide_index=True,
)

st.markdown(
    """
### Limitations
- **One year of data:** trends are short-term and may partly reflect seasonal patterns.
- **One category:** only `stat.ML`, so the results don't describe all of machine learning.
- **Topic labels come from keywords:** some topics are broad or mixed (e.g. Bayesian inference became an umbrella topic).
- **Forced reassignment:** `reduce_outliers` puts every paper into a topic, which adds some noise.
- **Small monthly counts:** about 20 to 90 papers per topic per month, so single-month spikes are unreliable.
- **Settings matter:** `min_topic_size`, the UMAP settings and the random seed all change the topics.
"""
)
