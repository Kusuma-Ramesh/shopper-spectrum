# 🛒 Shopper Spectrum
Customer segmentation (RFM + KMeans) and product recommendations (item-based collaborative filtering) for an online retailer, delivered as a premium Streamlit dashboard.

## Run in PyCharm
1. **Extract** the ZIP and open the `shopper_spectrum` folder in PyCharm (*File → Open*).
2. **Interpreter:** *Settings → Project → Python Interpreter → Add Interpreter → Add Local Interpreter → Virtualenv* (Python 3.9+).
3. **Install packages** in the PyCharm terminal:
   ```bash
   pip install -r requirements.txt
   ```
4. **Start the app:**
   ```bash
   streamlit run app.py
   ```
   It opens at http://localhost:8501. (Or: *Run → Edit Configurations → + Python → Module name* `streamlit`, *Parameters* `run app.py`, working dir = project root.)

Trained models are already included in `models/` and `artifacts/`, so the app starts instantly. If they are missing or were built with a different scikit-learn version, the app retrains automatically (~10 s). To retrain manually: `python -m src.train`.

## Project layout
```
app.py                  Streamlit entry point + navigation
config.py               paths, constants, segment metadata
src/                    backend: data_prep, rfm, segmentation, recommender, analytics, train
ui/                     frontend: theme (CSS/Plotly), overview, eda, segmentation_page, predictor, recommender_page, about
data/online_retail.csv  dataset
models/                 saved KMeans pipeline + item recommender
artifacts/              pre-computed dashboard stats + RFM segments
notebooks/              Shopper_Spectrum.ipynb (executed, documented)  → pip install -r requirements-notebook.txt
```

## Pages
| Page | What it does |
|---|---|
| Overview | KPIs, monthly revenue/orders, segment donut, top products, weekday×hour heatmap |
| Data Explorer | data-quality funnel, country volume + map, top products, trends, monetary & RFM distributions |
| Segmentation | Elbow + silhouette, model comparison, 3-D RFM plot, cluster profiles, radar, business actions |
| Segment Predictor | **Module 2** — Recency / Frequency / Monetary inputs → *Predict Cluster* → segment label |
| Product Recommender | **Module 1** — product name → *Get Recommendations* → 5 similar products + similarity heatmap |

## Method (short)
* **Cleaning:** drop missing CustomerID, cancelled invoices (`C…`), qty ≤ 0 / price ≤ 0 (+ non-product lines & duplicates).
* **RFM:** Recency = last date in data − customer's last purchase; Frequency = #invoices; Monetary = total spend.
* **Clustering:** `log1p → StandardScaler → KMeans(k=4)`; Elbow, Silhouette, Davies-Bouldin; clusters labelled High-Value / Regular / Occasional / At-Risk from centroid averages.
* **Recommender:** binary CustomerID × Description matrix → cosine similarity between products → top-5 neighbours.
