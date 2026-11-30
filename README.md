# arXiv Topic Explorer

**What are statistical machine learning researchers working on, and how is it changing?**

This project collects a year of papers from arXiv's `stat.ML` category, finds the research topics in them with BERTopic, and tracks how each topic's share of papers changed month by month.

**Status:** analysis complete (v1). An interactive Streamlit app is in `app/`.

## Key findings

- **32 research topics** cover all 7,624 papers (26 Nov 2025 – 24 Nov 2026). The biggest are diffusion and generative models (777 papers), LLMs (622) and neural-network theory (611), followed by matrix/tensor methods, bandits and reinforcement learning.
- **LLM research is the clearest trend.** Its share held at about 7% of each month's papers until July, then rose steadily to about 9.5% by October: the biggest rise of any topic (+2.41 percentage points, first 3 full months vs last 3).
- **Most other topics were fairly stable**, moving by around ±1 percentage point (e.g. learning theory +1.72, conformal prediction +1.01, graphs −1.24, forecasting −1.11).
- **Outliers were mostly misplaced papers, not noise.** When reassigned, they landed disproportionately in causal treatment effects (126 → 256 papers) and Bayesian inference, likely because those methods are used inside many other areas.
- **Causal discovery and causal treatment effects stayed separate topics** in every model version, suggesting they are genuinely different research areas.

## Charts

Share of each month's papers for the six biggest topics:

![Share of stat.ML papers by topic](figures/topics_over_time.png)

The same data as a 3-month rolling average, which makes the trends easier to see (lines start in February because the average needs three months):

![Share of stat.ML papers by topic, 3-month rolling average](figures/topics_over_time_rolling.png)

## Method

1. **Collect** – `fetch_arxiv.py` queries the arXiv API for every paper listed in `stat.ML` (including cross-listed papers) over one year, 1,000 results per request, with a 3-second delay between requests and exponential backoff when rate-limited (HTTP 429). Duplicates are removed by paper ID.
2. **Explore and clean** – `explore.ipynb` looks at categories, papers per month and abstract lengths. It removes inline LaTeX maths (found in about a third of abstracts), line breaks and extra spaces, then builds the text for each paper as *title + cleaned abstract*.
3. **Embed** – each paper is turned into a 384-number vector with `all-MiniLM-L6-v2` (sentence-transformers). This takes about 10 minutes on a CPU, so the embeddings are cached and reused.
4. **Topic model** – BERTopic groups the papers: UMAP reduces the embeddings to 5 dimensions, HDBSCAN finds dense clusters (papers that fit nowhere become outliers), and c-TF-IDF picks keywords for each topic.
5. **Tune** – one change at a time:

   | Version | Topics | Outliers |
   |---|---|---|
   | Original | 97 | 2,898 (38.0%) |
   | + stop words | 97 | 2,898 (38.0%) |
   | + `min_topic_size=30` | 32 | 2,708 (35.5%) |
   | + `reduce_outliers` | 32 | 0 (0%) |

   Topic quality was checked by reading random samples of titles from each topic.
6. **Topics over time** – papers are counted per month per topic and converted to **shares** of each month's total, because the number of papers per month swings a lot with conference deadlines (about 430 in Dec/Jan vs about 990 in October). The first and last months are dropped because they are only partial.

## Project structure

| File | What it does |
|---|---|
| `fetch_arxiv.py` | Downloads the papers from the arXiv API into `data/papers.csv` |
| `explore.ipynb` | Exploratory analysis and text cleaning → `data/papers_clean.csv` |
| `topics.ipynb` | Embeddings, BERTopic, tuning, topics over time, findings |
| `prepare_app_data.py` | Writes the slim data files the app uses into `app/app_data/` |
| `app/` | Streamlit app: overview, topic explorer, trends, paper search, method |
| `figures/` | Charts used in this README |
| `requirements.txt` | Python packages |

The `data/` folder is not in the repo. Running the fetch script and notebooks recreates it.

## How to run

Use **Python 3.12** (64-bit). BERTopic's dependencies (such as numba and UMAP) did not install on Python 3.14 when this was built.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python fetch_arxiv.py        # takes a few minutes because of the API rate limit
```

Then run `explore.ipynb`, followed by `topics.ipynb`. The first run of `topics.ipynb` downloads the embedding model (about 90 MB) and computes the embeddings; later runs load them from `data/`.

## Streamlit app

The app has five pages: an overview, a topic explorer, trends over time, paper search and a method page.

`data/` is not committed, so the app reads small copies in `app/app_data/` instead. To create or refresh them after running the notebooks:

```bash
python prepare_app_data.py        # writes app/app_data/papers.csv.gz and topics.csv
pip install -r app/requirements.txt
streamlit run app/streamlit_app.py
```

Short topic names come from `app/app_data/topic_labels.csv`. Topics without a label fall back to their top keywords, and `prepare_app_data.py` lists them.

To deploy on Streamlit Community Cloud, point it at `app/streamlit_app.py`. It installs `app/requirements.txt`, which is much lighter than the analysis requirements.

## Limitations

- **One year of data** – trends are short-term and may partly reflect seasonal patterns.
- **One category** – only `stat.ML` (with cross-lists), so the results don't describe all of machine learning.
- **Topic labels come from keywords** – some topics are broad or mixed (e.g. Bayesian inference became an umbrella topic).
- **Forced reassignment** – `reduce_outliers` puts every paper into a topic, which adds some noise.
- **Small monthly counts** – about 20–90 papers per topic per month, so single-month spikes are unreliable.
- **Settings matter** – `min_topic_size`, the UMAP settings and the random seed all change the topics.

## Next steps

- More years of data to separate real trends from seasonal patterns.
- A stronger embedding model, a reassignment threshold for outliers, and a formal topic-quality metric (e.g. coherence).
