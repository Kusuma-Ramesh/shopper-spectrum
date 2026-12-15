# 🛒 Shopper Spectrum

**Customer segmentation and product recommendations for e-commerce** — an end-to-end machine learning project with a premium Streamlit dashboard.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-7c5cff?style=for-the-badge&logo=streamlit&logoColor=white)](https://shopper-spectrum-ptmcjl6oxrzi3c35ohsyyz.streamlit.app/)

### 👉 **Live app: https://shopper-spectrum-ptmcjl6oxrzi3c35ohsyyz.streamlit.app/**

> The app is hosted on Streamlit Community Cloud's free tier. If it has been idle, the first load can take about 30 seconds to wake up.

---

## ✨ What it does

| Module | Description |
|---|---|
| **Customer Segmentation** | Groups customers by **Recency, Frequency and Monetary** value (RFM) using KMeans, and labels them **High-Value, Regular, Occasional or At-Risk**. |
| **Segment Predictor** | Enter Recency, Frequency and Monetary values, press **Predict Cluster**, and get the segment, a recommended business action and affinity scores. |
| **Product Recommender** | Enter a product name, press **Get Recommendations**, and get the 5 most similar products using **item-based collaborative filtering** (cosine similarity). |
| **Analytics dashboard** | Overview KPIs, data-quality funnel, country and product analysis, purchase trends, RFM distributions, 3D cluster explorer and similarity heatmaps. |

## 🖼️ Screenshots

<!-- Add your screenshots to docs/screenshots/ and keep or rename these lines -->
| Overview | Segmentation |
|---|---|
| ![Overview](docs/screenshots/overview.png) | ![Segmentation](docs/screenshots/segmentation.png) |

| Segment Predictor | Product Recommender |
|---|---|
| ![Predictor](docs/screenshots/predictor.png) | ![Recommender](docs/screenshots/recommender.png) |

## 📊 Key results

Dataset: the Online Retail transactions (01 Dec 2022 – 09 Dec 2023), 541,909 raw rows.

- **388,098** clean transaction lines → **4,322** customers, **18,241** orders, **£8.30M** revenue.
- **KMeans (k = 4)** on log-transformed, standardised RFM: **silhouette 0.339**, Davies-Bouldin 1.011. It beat hierarchical (Ward) clustering (0.328 / 1.048) and, unlike it, can score new customers.
- **3,240 products** in the recommender (products bought by at least 5 customers).

| Segment | Customers | Avg recency | Avg orders | Avg spend | Share of revenue |
|---|---|---|---|---|---|
| 👑 High-Value | 688 (16%) | 12 days | 13.8 | £7,803 | **65%** |
| 🛍️ Regular | 1,184 (27%) | 70 days | 4.0 | £1,637 | 23% |
| 🎯 Occasional | 824 (19%) | 17 days | 2.2 | £552 | 6% |
| ⚠️ At-Risk | 1,626 (38%) | 182 days | 1.3 | £334 | 7% |

**Why k = 4?** k = 2 has the highest silhouette but only separates "good" from "bad" customers. The business needs four actionable segments, and k = 4 scores the same silhouette as k = 3.

## 🧹 Data cleaning

1. Remove rows with a missing `CustomerID`.
2. Exclude cancelled invoices (`InvoiceNo` starting with `C`).
3. **Drop orders that a cancellation fully reversed** (same customer, product and quantity). Without this step, two cancelled orders of 70,000+ units inflated revenue and topped the product charts.
4. Remove rows with zero or negative quantity or price.
5. Remove non-product lines (postage, fees), blank descriptions and exact duplicates.

## 🧠 Method

- **Segmentation:** `log1p → StandardScaler → KMeans(k=4)`. Model selection uses the elbow curve, silhouette score and Davies-Bouldin index. Clusters are labelled from their centroid averages.
- **Recommendation:** binary CustomerID × product matrix → cosine similarity between products → top 5 neighbours. Free-text input is matched to the closest product name, with "Did you mean…" suggestions.

## 🧰 Tech stack

Python · Pandas · NumPy · scikit-learn · SciPy · Plotly · Streamlit · Joblib

## 📁 Project structure

```
app.py                  Streamlit entry point and navigation
config.py               paths, constants and segment metadata
src/                    backend: data_prep, rfm, segmentation, recommender, analytics, train
ui/                     frontend: theme (CSS + Plotly), overview, eda, segmentation_page,
                        predictor, recommender_page, about
data/online_retail.csv  dataset
models/                 saved KMeans pipeline and item recommender
artifacts/              pre-computed dashboard statistics and RFM segments
notebooks/              Shopper_Spectrum.ipynb (end-to-end analysis)
```

## 🚀 Run locally

```bash
git clone <your-repository-url>
cd shopper-spectrum
python -m venv .venv
# Windows: .\.venv\Scripts\Activate.ps1      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501. Trained models are included. To retrain them, run `python -m src.train`. If the saved models are missing or incompatible with your library versions, the app retrains them automatically on first start (about 10–35 seconds).

To open the notebook: `pip install -r requirements-notebook.txt`, then open `notebooks/Shopper_Spectrum.ipynb`.

## 👩‍💻 Author

**Kusuma R** — BE Computer Science, AI/ML Intern
GitHub: [Kusuma-Ramesh](https://github.com/Kusuma-Ramesh)
