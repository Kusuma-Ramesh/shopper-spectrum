"""Streamlit module 2 — Customer Segmentation (predict a cluster from R, F, M)."""
import html as _h

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config import SEGMENTS
from src.segmentation import predict_segment
from ui.theme import hero, html, plot, section

PRESETS = {
    "👑 Champion": (4, 25, 9000.0),
    "🛍️ Loyal-ish": (60, 4, 1700.0),
    "🎯 Newcomer": (15, 2, 500.0),
    "⚠️ Drifting": (250, 1, 300.0),
}


def _apply(preset):
    st.session_state.r_in, st.session_state.f_in, st.session_state.m_in = preset
    st.session_state.pred = None


def render(A: dict, M: dict) -> None:
    hero("Module 2 · Real-time prediction", "Customer Segment Predictor",
         "Enter a customer's Recency, Frequency and Monetary value — the trained KMeans model returns the segment instantly.")
    st.session_state.setdefault("r_in", 30)
    st.session_state.setdefault("f_in", 5)
    st.session_state.setdefault("m_in", 1500.0)
    st.session_state.setdefault("pred", None)

    left, right = st.columns([1, 1.15], gap="large")
    with left:
        section("Customer behaviour")
        st.number_input("Recency (days since last purchase)", min_value=0, max_value=2000, step=1, key="r_in")
        st.number_input("Frequency (number of purchases)", min_value=1, max_value=5000, step=1, key="f_in")
        st.number_input("Monetary (total spend, £)", min_value=0.0, max_value=5_000_000.0, step=50.0, format="%.2f", key="m_in")
        if st.button("Predict Cluster", key="predict_btn"):
            st.session_state.pred = predict_segment(M, st.session_state.r_in, st.session_state.f_in, st.session_state.m_in)
            st.session_state.pred["inputs"] = (st.session_state.r_in, st.session_state.f_in, st.session_state.m_in)
        st.caption("Quick presets")
        cols = st.columns(2)
        for i, (name, vals) in enumerate(PRESETS.items()):
            cols[i % 2].button(name, key=f"pre{i}", on_click=_apply, args=(vals,), type="secondary")

    with right:
        pred = st.session_state.pred
        if not pred:
            html('<div class="glass" style="text-align:center;padding:3.5rem 1.5rem"><div style="font-size:3rem" class="ic">🔮</div>'
                 '<h3 style="margin:.6rem 0 .3rem">Awaiting input</h3><p style="color:#8b95b3;margin:0">'
                 'Fill in the three values and press <b>Predict Cluster</b>.</p></div>')
        else:
            m = SEGMENTS[pred["label"]]
            html(f'<div class="result" style="--c:{m["color"]}"><span class="ic">{m["icon"]}</span>'
                 f'<div style="color:#aab3d1;font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;margin-top:.5rem">'
                 f'This customer belongs to · cluster {pred["cluster"]}</div><div class="big">{pred["label"]}</div>'
                 f'<p style="color:#cfd6ee;margin:.4rem 0 1rem">{m["blurb"]}</p>'
                 f'<div style="padding:.8rem 1rem;border-radius:14px;background:rgba(0,0,0,.25);font-size:.88rem">'
                 f'<b>Recommended action:</b> {m["action"]}</div></div>')
            section("Segment affinity", "How close the customer is to each cluster centre")
            bars = "".join(
                f'<div class="prob"><div class="row"><span>{SEGMENTS[s]["icon"]} {s}</span><b>{p*100:.0f}%</b></div>'
                f'<div class="track"><i style="width:{p*100:.1f}%;background:{SEGMENTS[s]["color"]};animation-delay:{i*120}ms"></i></div></div>'
                for i, (s, p) in enumerate(sorted(pred["probs"].items(), key=lambda kv: -kv[1])))
            html(f'<div class="glass">{bars}</div>')

    pred = st.session_state.pred
    if pred:
        r, f, mo = pred["inputs"]
        rfm = A["rfm"]
        section("Where this customer sits", "Star = your input, dots = real customers")
        c1, c2 = st.columns([1.5, 1])
        with c1:
            fig = px.scatter(rfm, x="Frequency", y="Monetary", color="Segment", log_x=True, log_y=True, opacity=.45,
                             color_discrete_map={s: v["color"] for s, v in SEGMENTS.items()})
            fig.add_scatter(x=[max(f, 1)], y=[max(mo, 1)], mode="markers", name="Input",
                            marker=dict(symbol="star", size=24, color="#fff", line=dict(color=SEGMENTS[pred["label"]]["color"], width=3)))
            fig.update_layout(legend=dict(orientation="h", y=1.12))
            plot(fig, 400, "pred_scatter")
        with c2:
            pct = {"Recency (fresher than)": (rfm["Recency"] > r).mean() * 100,
                   "Frequency (more than)": (rfm["Frequency"] < f).mean() * 100,
                   "Monetary (more than)": (rfm["Monetary"] < mo).mean() * 100}
            fig = go.Figure(go.Bar(x=list(pct.values()), y=list(pct), orientation="h", text=[f"{v:.0f}%" for v in pct.values()],
                                   textposition="outside", cliponaxis=False,
                                   marker=dict(color=["#7c5cff", "#22d3ee", "#22d3a6"])))
            fig.update_layout(title="Percentile vs all customers", xaxis=dict(range=[0, 118], tickvals=[0, 25, 50, 75, 100], title="% of customers"))
            plot(fig, 400, "pred_pct")