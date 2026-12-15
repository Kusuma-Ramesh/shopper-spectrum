"""Shopper Spectrum — Streamlit entry point.   Run:  streamlit run app.py"""
import joblib
import streamlit as st

import config
from ui import about, eda, overview, predictor, recommender_page, segmentation_page
from ui.theme import html, inject_css

st.set_page_config(page_title="Shopper Spectrum", page_icon="🛒", layout="wide", initial_sidebar_state="expanded")
inject_css()


@st.cache_resource(show_spinner="Loading models …")
def load_assets():
    """Load persisted artifacts; (re)train them if missing or incompatible with this machine's library versions."""
    needed = [config.KMEANS_PATH, config.RECO_PATH, config.ANALYTICS_PATH]
    try:
        if all(p.exists() for p in needed):
            return (joblib.load(config.ANALYTICS_PATH), joblib.load(config.KMEANS_PATH), joblib.load(config.RECO_PATH))
    except Exception:  # e.g. scikit-learn version mismatch -> rebuild locally
        pass
    from src import train
    with st.spinner("First run — training models (≈10 s) …"):
        train.run(verbose=False)
    return (joblib.load(config.ANALYTICS_PATH), joblib.load(config.KMEANS_PATH), joblib.load(config.RECO_PATH))


A, M, R = load_assets()

NAV = {
    "🏠  Overview": lambda: overview.render(A),
    "🔎  Data Explorer": lambda: eda.render(A),
    "🧬  Segmentation": lambda: segmentation_page.render(A, M),
    "🎯  Segment Predictor": lambda: predictor.render(A, M),
    "✨  Product Recommender": lambda: recommender_page.render(R),
    "📘  Documentation": lambda: about.render(),
}

with st.sidebar:
    html('<div class="brand"><div class="logo">🛒</div><div><b>Shopper Spectrum</b><span>Retail Intelligence</span></div></div>')
    page = st.radio("Navigation", list(NAV), label_visibility="collapsed")
    k = A["kpis"]
    html(f'<div class="side-foot"><span class="dot"></span><b>Models online</b><br>'
         f'KMeans · silhouette {M["silhouette"]:.2f}<br>Item-CF · {len(R.products):,} products<br>'
         f'{k["customers"]:,} customers analysed</div>')

NAV[page]()
