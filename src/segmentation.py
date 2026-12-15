"""Step 4 — clustering: scaling, model selection, labelling, persistence."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import davies_bouldin_score, silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

from config import K_RANGE, N_CLUSTERS, RANDOM_STATE

FEATURES = ["Recency", "Frequency", "Monetary"]


def make_pipeline(k: int = N_CLUSTERS) -> Pipeline:
    """log1p (tames the heavy right-skew) -> StandardScaler -> KMeans."""
    return Pipeline([
        ("log", FunctionTransformer(np.log1p, validate=False)),
        ("scale", StandardScaler()),
        ("kmeans", KMeans(n_clusters=k, n_init=20, random_state=RANDOM_STATE)),
    ])


def scaled_matrix(rfm: pd.DataFrame) -> np.ndarray:
    pipe = make_pipeline().fit(rfm[FEATURES])
    return pipe[:-1].transform(rfm[FEATURES])


def elbow_silhouette(X: np.ndarray) -> pd.DataFrame:
    """Inertia, silhouette and Davies-Bouldin for each k (Elbow + Silhouette)."""
    rows = []
    for k in K_RANGE:
        km = KMeans(n_clusters=k, n_init=10, random_state=RANDOM_STATE).fit(X)
        rows.append(dict(k=k, inertia=km.inertia_,
                         silhouette=silhouette_score(X, km.labels_),
                         davies_bouldin=davies_bouldin_score(X, km.labels_)))
    return pd.DataFrame(rows)


def compare_algorithms(X: np.ndarray, k: int = N_CLUSTERS) -> pd.DataFrame:
    """KMeans vs Hierarchical (Ward) at the chosen k; KMeans is kept because it can predict new points."""
    out = []
    for name, model in [("KMeans", KMeans(n_clusters=k, n_init=20, random_state=RANDOM_STATE)),
                        ("Hierarchical (Ward)", AgglomerativeClustering(n_clusters=k))]:
        lab = model.fit_predict(X)
        out.append(dict(model=name, silhouette=silhouette_score(X, lab),
                        davies_bouldin=davies_bouldin_score(X, lab)))
    return pd.DataFrame(out)


def label_clusters(rfm: pd.DataFrame, cluster_col: str = "Cluster") -> dict[int, str]:
    """Interpret centroids (original scale) into the four business segments from the brief.

    High-Value : low recency days, high F, high M
    At-Risk    : the largest recency (long time since last purchase) among the rest
    Regular    : of the remaining two, the higher spender / more frequent
    Occasional : the other one (low F, low M)
    """
    prof = rfm.groupby(cluster_col)[FEATURES].mean()
    rank = prof.rank()
    value_score = rank["Frequency"] + rank["Monetary"] - rank["Recency"]
    labels = {int(value_score.idxmax()): "High-Value"}

    rest = prof.drop(index=list(labels))
    at_risk = int(rest["Recency"].idxmax())
    labels[at_risk] = "At-Risk"

    rest = rest.drop(index=at_risk)
    ordered = (rest["Frequency"].rank() + rest["Monetary"].rank()).sort_values()
    labels[int(ordered.index[-1])] = "Regular"
    for c in ordered.index[:-1]:
        labels[int(c)] = "Occasional"
    # safety net if k != 4: any unlabelled cluster becomes Occasional
    for c in prof.index:
        labels.setdefault(int(c), "Occasional")
    return labels


def train(rfm: pd.DataFrame, k: int = N_CLUSTERS):
    """Fit the final pipeline, attach labels, return (artifact_dict, rfm_with_clusters)."""
    pipe = make_pipeline(k).fit(rfm[FEATURES])
    rfm = rfm.copy()
    rfm["Cluster"] = pipe.predict(rfm[FEATURES])
    mapping = label_clusters(rfm)
    rfm["Segment"] = rfm["Cluster"].map(mapping)
    X = pipe[:-1].transform(rfm[FEATURES])
    artifact = dict(
        pipeline=pipe, label_map=mapping, features=FEATURES,
        silhouette=float(silhouette_score(X, rfm["Cluster"])),
        davies_bouldin=float(davies_bouldin_score(X, rfm["Cluster"])),
        inertia=float(pipe["kmeans"].inertia_), k=k,
    )
    return artifact, rfm


def predict_segment(artifact: dict, recency: float, frequency: float, monetary: float) -> dict:
    """Score one customer. Returns cluster id, label and distance-based confidence."""
    pipe = artifact["pipeline"]
    row = pd.DataFrame([[recency, frequency, monetary]], columns=artifact["features"])
    cid = int(pipe.predict(row)[0])
    dist = pipe["kmeans"].transform(pipe[:-1].transform(row))[0]
    # softmax over negative distances -> pseudo-probability of each segment
    w = np.exp(-dist) / np.exp(-dist).sum()
    probs = {artifact["label_map"][i]: float(w[i]) for i in range(len(w))}
    return dict(cluster=cid, label=artifact["label_map"][cid], probs=probs)
