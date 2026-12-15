"""Executive overview dashboard."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config import SEGMENTS
from ui.theme import PALETTE, fmt_money, hero, kpi_row, plot, section


def render(A: dict) -> None:
    k = A["kpis"]
    hero("Executive overview", "Shopper Spectrum",
         "Customer segmentation &amp; product recommendations for an online retailer — "
         f"{k['start']:%d %b %Y} → {k['end']:%d %b %Y}.")
    kpi_row([
        ("💷", "Revenue", fmt_money(k["revenue"]), "after cleaning"),
        ("🧾", "Orders", f"{k['orders']:,}", f"AOV £{k['aov']:,.0f}"),
        ("👥", "Customers", f"{k['customers']:,}", f"{k['countries']} countries"),
        ("📦", "Products", f"{k['products']:,}", "unique items sold"),
    ])

    daily = A["daily"].copy()
    monthly = daily.set_index("InvoiceDate").resample("MS").agg({"Revenue": "sum", "Orders": "sum"}).reset_index()
    c1, c2 = st.columns([1.7, 1])
    with c1:
        fig = go.Figure()
        fig.add_bar(x=monthly["InvoiceDate"], y=monthly["Revenue"], name="Revenue", marker_color="#7c5cff", opacity=.85)
        fig.add_scatter(x=monthly["InvoiceDate"], y=monthly["Orders"], name="Orders", yaxis="y2",
                        mode="lines+markers", line=dict(color="#22d3ee", width=3, shape="spline"))
        fig.update_layout(title="Monthly revenue &amp; orders", yaxis2=dict(overlaying="y", side="right", showgrid=False),
                          legend=dict(orientation="h", y=1.12, x=.55), hovermode="x unified", margin=dict(l=20, r=55, t=50, b=40))
        plot(fig, 380, "ov_monthly")
        st.caption("Dec 2023 is a partial month — the data ends on 9 Dec 2023, hence the drop at the end.")
    with c2:
        seg = A["rfm"]["Segment"].value_counts().reset_index()
        seg.columns = ["Segment", "Customers"]
        fig = px.pie(seg, names="Segment", values="Customers", hole=.62, color="Segment",
                     color_discrete_map={s: m["color"] for s, m in SEGMENTS.items()}, title="Customer segments")
        fig.update_traces(textinfo="percent", marker=dict(line=dict(color="#070b17", width=3)), pull=.02)
        fig.update_layout(legend=dict(orientation="h", y=-.05), annotations=[dict(
            text=f"<b>{k['customers']:,}</b><br>customers", showarrow=False, font=dict(size=15, color="#fff"))])
        plot(fig, 380, "ov_donut")

    c3, c4 = st.columns(2)
    with c3:
        top = A["products"].nlargest(10, "Revenue").sort_values("Revenue")
        fig = px.bar(top, x="Revenue", y="Description", orientation="h", title="Top 10 products by revenue",
                     color="Revenue", color_continuous_scale=["#3b2fa8", "#7c5cff", "#22d3ee"])
        fig.update_layout(coloraxis_showscale=False, yaxis_title=None)
        plot(fig, 400, "ov_top")
    with c4:
        heat = A["heat"]
        fig = go.Figure(go.Heatmap(z=heat.values, x=heat.columns, y=heat.index, colorscale="Viridis",
                                   hovertemplate="%{y} %{x}:00 → %{z} orders<extra></extra>"))
        fig.update_layout(title="When customers buy (orders by weekday × hour)", yaxis=dict(autorange="reversed"))
        plot(fig, 400, "ov_heat")

    section("Segment snapshot", "Average behaviour of each customer segment")
    rfm = A["rfm"]
    prof = rfm.groupby("Segment").agg(Customers=("CustomerID", "count"), Recency=("Recency", "mean"),
                                      Frequency=("Frequency", "mean"), Monetary=("Monetary", "mean"))
    cols = st.columns(4)
    for col, name in zip(cols, ["High-Value", "Regular", "Occasional", "At-Risk"]):
        m, p = SEGMENTS[name], prof.loc[name]
        col.markdown(
            f'<div class="kpi" style="border-color:{m["color"]}55"><div class="ico">{m["icon"]}</div>'
            f'<div class="lbl">{name}</div><div class="val" style="color:{m["color"]}">{int(p.Customers):,}</div>'
            f'<div class="sub">R {p.Recency:.0f}d · F {p.Frequency:.1f} · M £{p.Monetary:,.0f}</div></div>',
            unsafe_allow_html=True)
