"""Step 3 — Exploratory data analysis."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from config import SEGMENTS
from ui.theme import hero, plot, section, table


def render(A: dict) -> None:
    hero("Step 1-3 · Data exploration", "Exploratory Data Analysis",
         "Data quality, country &amp; product performance, purchase trends, monetary distributions and RFM shapes.")
    tabs = st.tabs(["🧹 Data quality", "🌍 Countries", "🏆 Products", "📈 Trends", "💰 Monetary", "📐 RFM"])

    # ---------------------------------------------------------------- quality
    with tabs[0]:
        q, funnel = A["quality"], A["funnel"]
        c1, c2 = st.columns([1.2, 1])
        with c1:
            fig = go.Figure(go.Funnel(y=[f[0] for f in funnel], x=[f[1] for f in funnel], textinfo="value+percent initial",
                                      marker=dict(color=["#7c5cff", "#6c8cff", "#22d3ee", "#22d3a6", "#f5b942"])))
            fig.update_layout(title="Preprocessing funnel", margin=dict(l=180))
            plot(fig, 380, "q_funnel")
        with c2:
            miss = pd.Series(q["missing"]).rename("Missing").reset_index()
            miss.columns = ["Column", "Missing"]
            fig = px.bar(miss, x="Missing", y="Column", orientation="h", title="Missing values (raw data)",
                         color="Missing", color_continuous_scale=["#22d3a6", "#f5b942", "#ff5d7a"])
            fig.update_layout(coloraxis_showscale=False, yaxis_title=None)
            plot(fig, 380, "q_missing")
        section("Unusual records found in the raw file")
        c = st.columns(4)
        c[0].metric("Raw rows", f"{q['rows']:,}")
        c[1].metric("Exact duplicates", f"{q['duplicates']:,}")
        c[2].metric("Cancelled invoices (C…)", f"{q['cancelled_invoices']:,}")
        c[3].metric("Qty ≤ 0 / Price ≤ 0", f"{q['non_positive_qty']:,} / {q['non_positive_price']:,}")
        dt = pd.DataFrame({"Column": list(q["dtypes"]), "Data type": list(q["dtypes"].values())})
        table(dt)

    # ---------------------------------------------------------------- countries
    with tabs[1]:
        a, b = st.columns([1, 3])
        excl = a.toggle("Exclude United Kingdom", value=False, help="UK dominates volume; hide it to compare the rest")
        n = a.slider("Countries shown", 5, 25, 12)
        metric = a.radio("Metric", ["Transactions", "Revenue", "Customers"])
        d = A["country"]
        d = d[d["Country"] != "United Kingdom"] if excl else d
        d = d.nlargest(n, metric).sort_values(metric)
        with b:
            fig = px.bar(d, x=metric, y="Country", orientation="h", color=metric,
                         color_continuous_scale=["#3b2fa8", "#7c5cff", "#22d3ee"], title=f"{metric} by country")
            fig.update_layout(coloraxis_showscale=False, yaxis_title=None)
            plot(fig, 120 + 28 * n, "c_bar")
        world = A["country"]
        fig = px.choropleth(world, locations="Country", locationmode="country names", color="Transactions",
                            color_continuous_scale="Purples", title="Transaction volume map", hover_data=["Revenue", "Customers"])
        fig.update_geos(bgcolor="rgba(0,0,0,0)", showframe=False, showcoastlines=False, landcolor="#141a33",
                        showocean=True, oceancolor="#070b17", projection_type="natural earth")
        plot(fig, 420, "c_map")

    # ---------------------------------------------------------------- products
    with tabs[2]:
        a, b = st.columns([1, 3])
        by = a.radio("Rank by", ["Quantity", "Revenue", "Buyers"], key="prod_by")
        n = a.slider("Products shown", 5, 30, 15, key="prod_n")
        d = A["products"].nlargest(n, by).sort_values(by)
        with b:
            fig = px.bar(d, x=by, y="Description", orientation="h", color=by,
                         color_continuous_scale=["#3b2fa8", "#7c5cff", "#22d3ee"], title=f"Top-selling products by {by.lower()}")
            fig.update_layout(coloraxis_showscale=False, yaxis_title=None, margin=dict(l=260))
            plot(fig, 130 + 26 * n, "p_bar")

    # ---------------------------------------------------------------- trends
    with tabs[3]:
        a, b = st.columns([1, 3])
        gran = a.radio("Granularity", ["Daily", "Weekly", "Monthly"], index=1)
        met = a.radio("Metric", ["Revenue", "Orders"], key="tr_m")
        rule = {"Daily": "D", "Weekly": "W", "Monthly": "MS"}[gran]
        d = A["daily"].set_index("InvoiceDate")[[met]].resample(rule).sum().reset_index()
        with b:
            fig = px.area(d, x="InvoiceDate", y=met, title=f"{gran} {met.lower()}")
            fig.update_traces(line=dict(color="#22d3ee", width=2.5, shape="spline"), fillcolor="rgba(124,92,255,.28)")
            fig.update_layout(hovermode="x unified", xaxis=dict(rangeslider=dict(visible=True, thickness=.06)))
            plot(fig, 430, "t_area")

    # ---------------------------------------------------------------- monetary
    with tabs[4]:
        rfm = A["rfm"]
        c1, c2 = st.columns(2)
        with c1:
            fig = px.histogram(A["invoice_amounts"].clip(upper=A["invoice_amounts"].quantile(.99)), nbins=60,
                               title="Spend per transaction (clipped at 99th pct)", color_discrete_sequence=["#7c5cff"])
            fig.update_layout(showlegend=False, xaxis_title="Invoice value (£)", yaxis_title="Invoices")
            plot(fig, 380, "m_tx")
        with c2:
            fig = px.histogram(rfm, x="Monetary", nbins=60, log_x=True, title="Total spend per customer (log scale)",
                               color_discrete_sequence=["#22d3ee"])
            fig.update_layout(showlegend=False, yaxis_title="Customers")
            plot(fig, 380, "m_cust")

    # ---------------------------------------------------------------- RFM
    with tabs[5]:
        rfm = A["rfm"]
        fig = make_subplots(rows=1, cols=3, subplot_titles=("Recency (days)", "Frequency (orders)", "Monetary (£, log)"))
        for i, (c, col) in enumerate([("Recency", "#7c5cff"), ("Frequency", "#22d3ee"), ("Monetary", "#22d3a6")], 1):
            v = rfm[c] if c != "Monetary" else np.log10(rfm[c].clip(lower=1))
            if c == "Frequency":
                v = v.clip(upper=v.quantile(.99))
            fig.add_histogram(x=v, nbinsx=50, marker_color=col, showlegend=False, row=1, col=i)
        plot(fig, 360, "r_hist")
        c1, c2 = st.columns(2)
        with c1:
            corr = rfm[["Recency", "Frequency", "Monetary"]].corr(method="spearman").round(2)
            fig = px.imshow(corr, text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1, title="Spearman correlation")
            plot(fig, 360, "r_corr")
        with c2:
            fig = px.scatter(rfm.sample(min(2500, len(rfm)), random_state=1), x="Frequency", y="Monetary", color="Recency",
                             log_x=True, log_y=True, color_continuous_scale="Turbo", title="Frequency vs Monetary (colour = recency)", opacity=.75)
            plot(fig, 360, "r_scatter")

