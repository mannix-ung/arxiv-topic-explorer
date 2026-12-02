import pandas as pd
import streamlit as st


@st.cache_data
def load_data():
        papers = pd.read_csv("data/papers_with_topics.csv")
        topics = pd.read_csv("data/topic_info_final.csv")
        papers = papers[papers["month"] != "2025-11"]
        return papers, topics


label_map = {
    0: "Diffusion models", 1: "LLMs", 2: "Neural networks",
    3: "Bandits & regret", 4: "Reinforcement learning", 5: "Time-series forecasting",
    6: "Matrix & tensor methods", 7: "Graph learning", 8: "Conformal prediction",
    9: "Stochastic gradient methods", 10: "Transformers & attention", 11: "Clustering",
    12: "Causal discovery", 13: "Causal treatment effects", 14: "Bayesian inference",
    15: "Differential privacy", 16: "Optimisation & experimental design", 17: "Representation learning",
    18: "Classification", 19: "High-dimensional learning", 20: "Tree-based models",
    21: "Survival analysis", 22: "Gaussian processes", 23: "Inverse problems",
    24: "Fairness", 25: "Physics-informed ML", 26: "Anomaly detection",
    27: "Quantum ML", 28: "Change-point detection", 29: "Federated learning",
    30: "Filtering & data assimilation", 31: "Missing-data imputation",
}