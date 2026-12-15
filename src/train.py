"""End-to-end training pipeline.   Run:  python -m src.train"""
from __future__ import annotations

import time

import joblib

from config import (ANALYTICS_PATH, ARTIFACTS_DIR, KMEANS_PATH, MODELS_DIR, RECO_PATH, RFM_PATH)
from src import data_prep, recommender, rfm as rfm_mod, segmentation, analytics


def run(verbose: bool = True) -> None:
    t0 = time.time()
    log = print if verbose else (lambda *a, **k: None)
    MODELS_DIR.mkdir(exist_ok=True); ARTIFACTS_DIR.mkdir(exist_ok=True)

    log("1/5 Loading & auditing raw data ...")
    raw = data_prep.load_raw()
    quality = data_prep.quality_report(raw)

    log("2/5 Cleaning ...")
    df, funnel = data_prep.clean(raw)
    log("    ", funnel[-1])

    log("3/5 RFM + clustering ...")
    rfm = rfm_mod.build_rfm(df)
    X = segmentation.scaled_matrix(rfm)
    sweep = segmentation.elbow_silhouette(X)
    compare = segmentation.compare_algorithms(X)
    artifact, rfm = segmentation.train(rfm)
    artifact["sweep"] = sweep
    artifact["compare"] = compare
    joblib.dump(artifact, KMEANS_PATH, compress=3)
    rfm.to_csv(RFM_PATH, index=False)
    log("     labels:", artifact["label_map"], "| silhouette: %.3f" % artifact["silhouette"])

    log("4/5 Item-based collaborative filtering ...")
    reco = recommender.ItemRecommender(df)
    joblib.dump(reco, RECO_PATH, compress=3)
    log("     products in model:", len(reco.products))

    log("5/5 Dashboard analytics ...")
    joblib.dump(analytics.build_analytics(df, rfm, funnel, quality), ANALYTICS_PATH, compress=3)
    log(f"Done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    run()
