"""Step 4 — clustering results & interpretation."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from config import N_CLUSTERS, SEGMENTS
from ui.theme import hero, html, kpi_row, plot, section, table

CMAP = {s: m["color"] for s, m in SEGMENTS.items()}


def render(A: dict, M: dict) -> None:
    hero("Step 4 · Clustering", "Customer Segmentation",
         "RFM features → log transform → StandardScaler → KMeans. Model selection with Elbow, Silhouette and Davies-Bouldin.")
    rfm, sweep = A["rfm"], M["sweep"]
    kpi_row([("🎯", "Clusters (k)", str(M["k"]), "business-driven, 4 segments"),
             ("📏", "Silhouette", f"{M['silhouette']:.3f}", "higher is better"),
             ("📉", "Davies-Bouldin", f"{M['davies_bouldin']:.3f}", "lower is better"),
             ("🧮", "Inertia", f"{M['inertia']:,.0f}", "within-cluster SSE")])

    section("Choosing the number of clusters", "Elbow curve and silhouette score across k = 2 … 10")
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Elbow method (inertia)", "Silhouette score"))
    fig.add_scatter(x=sweep["k"], y=sweep["inertia"], mode="lines+markers", line=dict(color="#7c5cff", width=3, shape="spline"),
                    marker=dict(size=9), name="Inertia", row=1, col=1)
    fig.add_scatter(x=sweep["k"], y=sweep["silhouette"], mode="lines+markers", line=dict(color="#22d3ee", width=3, shape="spline"),
                    marker=dict(size=9), name="Silhouette", row=1, col=2)
    for c in (1, 2):
        fig.add_vline(x=N_CLUSTERS, line=dict(color="#ff5d7a", dash="dot"), row=1, col=c)
    fig.update_layout(showlegend=False)
    plot(fig, 360, "s_elbow")
    st.caption("k = 2 has the highest silhouette but only splits customers into 'good' vs 'bad'. The brief asks for four actionable "
               "segments, and k = 4 keeps a similar silhouette to k = 3 while giving the High-Value / Regular / Occasional / At-Risk split.")

    c1, c2 = st.columns([1, 1])
    with c1:
        section("Algorithm comparison")
        cmp_ = M["compare"].round(3).rename(columns={"model": "Model", "silhouette": "Silhouette ↑", "davies_bouldin": "Davies-Bouldin ↓"})
        table(cmp_)
        st.caption("KMeans scores best and — unlike hierarchical clustering — can score brand-new customers, so it is the saved model.")
    with c2:
        section("Cluster → segment mapping")
        mp = pd.DataFrame({"Cluster": list(M["label_map"]), "Segment": list(M["label_map"].values())}).sort_values("Cluster")
        table(mp)

    section("3-D RFM cluster explorer", "Drag to rotate · click legend items to isolate a segment")
    d = rfm.copy()
    d["log Frequency"], d["log Monetary"] = np.log1p(d["Frequency"]), np.log1p(d["Monetary"])
    fig = px.scatter_3d(d, x="Recency", y="log Frequency", z="log Monetary", color="Segment", color_discrete_map=CMAP,
                        hover_data=["CustomerID", "Frequency", "Monetary"], opacity=.8)
    fig.update_traces(marker=dict(size=3.2))
    fig.update_layout(scene=dict(xaxis=dict(backgroundcolor="rgba(0,0,0,0)", gridcolor="rgba(255,255,255,.1)"),
                                 yaxis=dict(backgroundcolor="rgba(0,0,0,0)", gridcolor="rgba(255,255,255,.1)"),
                                 zaxis=dict(backgroundcolor="rgba(0,0,0,0)", gridcolor="rgba(255,255,255,.1)")),
                      legend=dict(orientation="h", y=1.05), margin=dict(l=0, r=0, t=30, b=0))
    plot(fig, 560, "s_3d")

    section("Cluster profiles", "Average RFM per segment — this is how the labels were assigned")
    prof = rfm.groupby("Segment").agg(Customers=("CustomerID", "count"), Recency=("Recency", "mean"),
                                      Frequency=("Frequency", "mean"), Monetary=("Monetary", "mean"),
                                      Revenue=("Monetary", "sum")).reindex(list(SEGMENTS))
    prof["Share of customers"] = prof["Customers"] / prof["Customers"].sum() * 100
    prof["Share of revenue"] = prof["Revenue"] / prof["Revenue"].sum() * 100
    cols = st.columns(4)
    for col, (name, p) in zip(cols, prof.iterrows()):
        m = SEGMENTS[name]
        col.markdown(
            f'<div class="glass" style="border-color:{m["color"]}66"><div style="font-size:1.7rem">{m["icon"]}</div>'
            f'<div style="font-weight:700;font-size:1.1rem;color:{m["color"]}">{name}</div>'
            f'<div class="sub" style="color:#8b95b3;font-size:.8rem;margin:.3rem 0 .7rem">{m["blurb"]}</div>'
            f'<div class="mono" style="font-size:.8rem;line-height:1.8">Customers {int(p.Customers):,} ({p["Share of customers"]:.0f}%)<br>'
            f'Recency {p.Recency:.0f} days<br>Frequency {p.Frequency:.1f} orders<br>Monetary £{p.Monetary:,.0f}<br>'
            f'<b>{p["Share of revenue"]:.0f}% of revenue</b></div></div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        # radar of min-max scaled centroids (recency inverted so "outer = better")
        norm = prof[["Recency", "Frequency", "Monetary"]].copy()
        norm = (norm - norm.min()) / (norm.max() - norm.min())
        norm["Recency"] = 1 - norm["Recency"]
        fig = go.Figure()
        for name, r in norm.iterrows():
            vals = [r["Recency"], r["Frequency"], r["Monetary"], r["Recency"]]
            fig.add_scatterpolar(r=vals, theta=["Recency (recent ↑)", "Frequency", "Monetary", "Recency (recent ↑)"], name=name,
                                 fill="toself", line=dict(color=CMAP[name], width=2.5), opacity=.7)
        fig.update_layout(title="Segment fingerprints", polar=dict(bgcolor="rgba(0,0,0,0)",
                          radialaxis=dict(visible=True, showticklabels=False, gridcolor="rgba(255,255,255,.1)"),
                          angularaxis=dict(gridcolor="rgba(255,255,255,.1)")), legend=dict(orientation="h", y=-.1))
        plot(fig, 420, "s_radar")
    with c2:
        sh = prof[["Share of customers", "Share of revenue"]].reset_index().melt(id_vars="Segment", var_name="Metric", value_name="%")
        fig = px.bar(sh, x="Segment", y="%", color="Metric", barmode="group", title="Customers vs revenue share",
                     color_discrete_sequence=["#7c5cff", "#22d3ee"])
        fig.update_layout(legend=dict(orientation="h", y=1.12, x=.3))
        plot(fig, 420, "s_share")

    section("Recommended business actions")
    for name, m in SEGMENTS.items():
        html(f'<div class="rec" style="border-left:4px solid {m["color"]}"><div style="font-size:1.6rem">{m["icon"]}</div>'
             f'<div><div class="nm">{name}</div><div class="meta">{m["action"]}</div></div></div>')
