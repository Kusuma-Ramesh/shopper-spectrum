"""Streamlit module 1 — Product Recommendation (item-based collaborative filtering)."""
import html as _h

import plotly.express as px
import streamlit as st

from ui.theme import hero, html, plot, section


def _set_query(q: str) -> None:
    st.session_state.reco_q = q
    st.session_state.reco_go = True


def render(R) -> None:
    hero("Module 1 · Collaborative filtering", "Product Recommender",
         "Item-based collaborative filtering: cosine similarity between products computed from the CustomerID × Description purchase matrix.")
    st.session_state.setdefault("reco_q", "")
    st.session_state.setdefault("reco_go", False)

    tab_rec, tab_mat = st.tabs(["✨ Recommend", "🧩 Similarity matrix"])
    with tab_rec:
        st.text_input("Enter Product Name", key="reco_q", placeholder="e.g. WHITE HANGING HEART T-LIGHT HOLDER")
        if st.button("Get Recommendations", key="reco_btn"):
            st.session_state.reco_go = True

        st.caption("Popular products — click to try")
        pop = R.top_products(6)
        cols = st.columns(3)
        for i, p in enumerate(pop):
            cols[i % 3].button(p.title()[:34], key=f"pop{i}", on_click=_set_query, args=(p,), type="secondary")

        q = st.session_state.reco_q
        if st.session_state.reco_go and q.strip():
            match = R.resolve(q)
            if match is None:
                st.warning("No similar product found. Try another keyword (e.g. *heart*, *candle*, *lunch bag*).")
            else:
                if match != q.strip().upper():
                    st.info(f"Showing results for the closest match: **{match}**")
                recs = R.similar(match, 5)
                section(f"Customers who bought this also liked", f"Based on {R.popularity[R.index[match]]:,} buyers of “{match.title()}”")
                top = float(recs["Similarity"].max()) or 1.0
                cards = "".join(
                    f'<div class="rec" style="animation-delay:{i*110}ms"><div class="rank">{i+1}</div><div style="flex:1;min-width:0">'
                    f'<div class="nm">{_h.escape(r.Product)}</div><div class="meta">{r.Buyers:,} customers bought this</div>'
                    f'<div class="bar"><i style="width:{max(r.Similarity/top,0.04)*100:.0f}%"></i></div></div>'
                    f'<div class="score">{r.Similarity*100:.0f}%<small>similarity</small></div></div>'
                    for i, r in enumerate(recs.itertuples()))
                html(cards)
                with st.expander("Similarity heatmap for this recommendation"):
                    names = [match] + list(recs["Product"])
                    sm = R.similarity_matrix(names)
                    sm.index = sm.columns = [n[:28] for n in names]
                    fig = px.imshow(sm.round(2), text_auto=True, color_continuous_scale="Purples", zmin=0, zmax=1)
                    plot(fig, 460, "reco_local_heat")
        else:
            sug = R.suggest(q) if q.strip() else []
            if sug:
                st.caption("Did you mean…")
                for i, s in enumerate(sug):
                    st.button(s.title(), key=f"sug{i}", on_click=_set_query, args=(s,), type="secondary")
            elif not q.strip():
                html('<div class="glass" style="text-align:center;padding:2.5rem"><div style="font-size:2.6rem">🛒</div>'
                     '<p style="color:#8b95b3;margin:.4rem 0 0">Type a product name and press <b>Get Recommendations</b>.</p></div>')

    with tab_mat:
        n = st.slider("Number of top-selling products", 8, 30, 16)
        names = R.top_products(n)
        sm = R.similarity_matrix(names)
        sm.index = sm.columns = [x[:26] for x in names]
        fig = px.imshow(sm, color_continuous_scale="Viridis", zmin=0, zmax=1, aspect="auto",
                        title="Item-item cosine similarity (most popular products)")
        plot(fig, 620, "reco_matrix")
