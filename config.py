"""Central configuration for Shopper Spectrum."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "online_retail.csv"
MODELS_DIR = ROOT / "models"
ARTIFACTS_DIR = ROOT / "artifacts"

KMEANS_PATH = MODELS_DIR / "rfm_kmeans_pipeline.joblib"      # scaler + KMeans + label map
RECO_PATH = MODELS_DIR / "item_recommender.joblib"           # sparse item-user matrix + names
ANALYTICS_PATH = ARTIFACTS_DIR / "analytics.joblib"          # pre-computed dashboard stats
RFM_PATH = ARTIFACTS_DIR / "rfm_segments.csv"

RANDOM_STATE = 42
N_CLUSTERS = 4          # High-Value, Regular, Occasional, At-Risk
K_RANGE = range(2, 11)  # range explored with Elbow / Silhouette

# Non-product stock codes present in the raw data (postage, fees, adjustments ...)
NON_PRODUCT_CODES = {"POST", "D", "M", "DOT", "BANK CHARGES", "CRUK", "AMAZONFEE", "S", "B", "PADS", "C2"}

# Segment presentation metadata (used by the UI)
SEGMENTS = {
    "High-Value": dict(color="#22d3a6", icon="👑",
        blurb="Recent, frequent and big spenders — your best customers.",
        action="Reward with VIP perks, early access and loyalty tiers. Protect this group."),
    "Regular": dict(color="#6c8cff", icon="🛍️",
        blurb="Steady purchasers with healthy spend, but not premium yet.",
        action="Upsell and cross-sell bundles; nudge toward the High-Value tier."),
    "Occasional": dict(color="#f5b942", icon="🎯",
        blurb="Low frequency and low spend — casual or one-off buyers.",
        action="Seasonal promotions, free-shipping thresholds and reminder emails to build a habit."),
    "At-Risk": dict(color="#ff5d7a", icon="⚠️",
        blurb="Haven't purchased in a long time — drifting away.",
        action="Win-back campaigns, personalised discounts and 'we miss you' flows."),
}
