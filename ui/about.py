"""Methodology & deliverables checklist."""
import streamlit as st

from ui.theme import hero, html, section

STEPS = [
    ("Dataset understanding", "Structure, dtypes, missing values, duplicates, unusual records", "EDA → Data quality"),
    ("Preprocessing", "Drop null CustomerID, cancelled invoices (C…), qty ≤ 0 and price ≤ 0, plus orders fully reversed by a cancellation", "src/data_prep.py"),
    ("EDA", "Country volume, top products, trends, monetary &amp; RFM distributions, elbow, cluster profiles, similarity heatmap", "EDA · Segmentation · Recommender"),
    ("RFM features", "Recency, Frequency, Monetary per customer", "src/rfm.py"),
    ("Clustering", "log1p + StandardScaler + KMeans; Elbow, Silhouette, Davies-Bouldin; labelled segments", "src/segmentation.py"),
    ("Recommender", "Item-based CF, cosine similarity, top-5 similar products", "src/recommender.py"),
    ("Streamlit app", "Product recommendation module + customer segmentation module", "app.py · ui/"),
    ("Notebook", "Documented end-to-end notebook with visualisations &amp; model evaluation", "notebooks/Shopper_Spectrum.ipynb"),
]


def render() -> None:
    hero("Documentation", "How it works", "A map from every item in the project brief to where it lives in this codebase.")
    rows = "".join(
        f'<div class="rec" style="animation-delay:{i*70}ms"><div class="rank">✓</div><div style="flex:1"><div class="nm">{t}</div>'
        f'<div class="meta">{d}</div></div><div class="chip mono">{w}</div></div>' for i, (t, d, w) in enumerate(STEPS))
    html(rows)
    section("Pipeline")
    st.code("raw CSV → clean → RFM → log1p → StandardScaler → KMeans(k=4) → label by centroid\n"
            "raw CSV → clean → customer × product matrix → cosine similarity → top-5 neighbours", language="text")
    section("Re-train the models")
    st.code("python -m src.train", language="bash")
