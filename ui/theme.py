"""Visual identity: CSS, HTML component helpers and the Plotly theme."""
from __future__ import annotations

import re

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

PALETTE = ["#7c5cff", "#22d3ee", "#22d3a6", "#f5b942", "#ff5d7a", "#6c8cff", "#c084fc", "#fb923c"]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@500&display=swap');
:root{
  --bg:#070b17; --glass:rgba(255,255,255,.045); --glass2:rgba(255,255,255,.08);
  --line:rgba(255,255,255,.09); --text:#e8ecf8; --muted:#8b95b3;
  --violet:#7c5cff; --cyan:#22d3ee; --green:#22d3a6; --amber:#f5b942; --red:#ff5d7a;
  --grad:linear-gradient(120deg,#7c5cff 0%,#22d3ee 100%);
  --ease:cubic-bezier(.22,1,.36,1);
}
html,body,[class*="css"],.stApp{font-family:'Inter',system-ui,sans-serif!important;color:var(--text);}
.stApp{background:var(--bg);}
.stApp::before{content:"";position:fixed;inset:-20%;z-index:0;pointer-events:none;
  background:
   radial-gradient(40% 35% at 15% 10%,rgba(124,92,255,.28),transparent 70%),
   radial-gradient(35% 30% at 90% 15%,rgba(34,211,238,.18),transparent 70%),
   radial-gradient(40% 35% at 70% 95%,rgba(255,93,122,.14),transparent 70%);
  animation:aurora 22s ease-in-out infinite alternate;}
@keyframes aurora{from{transform:translate3d(-2%,-1%,0) scale(1)}to{transform:translate3d(3%,2%,0) scale(1.08)}}
header[data-testid="stHeader"]{background:transparent;}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"]{visibility:hidden;height:0;}
.block-container{padding-top:1.6rem!important;padding-bottom:4rem;max-width:1280px;position:relative;z-index:1;
  animation:pageIn .7s var(--ease) both;}
@keyframes pageIn{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
@keyframes fadeUp{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
@keyframes shimmer{to{background-position:200% center}}
@keyframes floaty{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(34,211,166,.55)}100%{box-shadow:0 0 0 14px rgba(34,211,166,0)}}
@keyframes grow{from{width:0}}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"]{background:linear-gradient(180deg,rgba(14,19,38,.96),rgba(8,12,26,.96));
  border-right:1px solid var(--line);backdrop-filter:blur(18px);}
[data-testid="stSidebar"] .block-container{animation:none;}
.brand{display:flex;gap:.75rem;align-items:center;padding:.4rem .2rem 1.2rem;}
.brand .logo{width:42px;height:42px;border-radius:13px;background:var(--grad);display:grid;place-items:center;
  font-size:1.3rem;box-shadow:0 8px 28px rgba(124,92,255,.45);animation:floaty 5s ease-in-out infinite;}
.brand b{font-size:1.08rem;letter-spacing:-.01em;display:block;line-height:1.1}
.brand span{font-size:.72rem;color:var(--muted);letter-spacing:.08em;text-transform:uppercase}
[data-testid="stSidebar"] [role="radiogroup"]{gap:.35rem;}
[data-testid="stSidebar"] [role="radiogroup"] label{background:transparent;border:1px solid transparent;border-radius:12px;
  padding:.62rem .85rem;transition:all .35s var(--ease);cursor:pointer;width:100%;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:var(--glass2);transform:translateX(5px);}
[data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"],
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){
  background:linear-gradient(120deg,rgba(124,92,255,.28),rgba(34,211,238,.14));border-color:rgba(124,92,255,.5);
  box-shadow:0 6px 24px rgba(124,92,255,.22);}
[data-testid="stSidebar"] [role="radiogroup"] label>div:first-child{display:none;}
[data-testid="stSidebar"] [role="radiogroup"] p{font-weight:500;font-size:.93rem;}
.side-foot{margin-top:1.4rem;padding:.9rem;border:1px solid var(--line);border-radius:14px;background:var(--glass);
  font-size:.76rem;color:var(--muted);line-height:1.5}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--green);margin-right:.45rem;animation:pulse 1.8s infinite}

/* ---------- hero ---------- */
.hero{position:relative;overflow:hidden;border:1px solid var(--line);border-radius:26px;padding:2.3rem 2.4rem;margin-bottom:1.5rem;
  background:linear-gradient(135deg,rgba(124,92,255,.22),rgba(34,211,238,.07) 55%,rgba(255,255,255,.02));
  animation:fadeUp .8s var(--ease) both;}
.hero::after{content:"";position:absolute;right:-60px;top:-60px;width:260px;height:260px;border-radius:50%;
  background:radial-gradient(circle,rgba(34,211,238,.35),transparent 65%);filter:blur(8px);animation:floaty 7s ease-in-out infinite;}
.hero .tag{display:inline-block;font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:#bfe9ff;
  border:1px solid rgba(34,211,238,.4);padding:.3rem .75rem;border-radius:99px;background:rgba(34,211,238,.08);margin-bottom:.9rem}
.hero h1{font-size:2.35rem;font-weight:800;letter-spacing:-.03em;margin:0 0 .5rem;line-height:1.1;
  background:linear-gradient(90deg,#fff,#c9b8ff,#9fe9ff,#fff);background-size:200% auto;-webkit-background-clip:text;
  background-clip:text;-webkit-text-fill-color:transparent;animation:shimmer 7s linear infinite;}
.hero p{color:#aab3d1;max-width:720px;font-size:1.02rem;margin:0}

/* ---------- cards ---------- */
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:1rem;margin-bottom:1.4rem}
.kpi{position:relative;background:var(--glass);border:1px solid var(--line);border-radius:20px;padding:1.15rem 1.2rem;
  backdrop-filter:blur(12px);transition:transform .4s var(--ease),border-color .4s,box-shadow .4s;animation:fadeUp .7s var(--ease) both;overflow:hidden}
.kpi:hover{transform:translateY(-6px);border-color:rgba(124,92,255,.55);box-shadow:0 18px 40px rgba(0,0,0,.35),0 0 0 1px rgba(124,92,255,.2)}
.kpi::before{content:"";position:absolute;inset:0 0 auto 0;height:3px;background:var(--grad);opacity:.85}
.kpi .ico{font-size:1.25rem;width:38px;height:38px;border-radius:12px;display:grid;place-items:center;background:var(--glass2);margin-bottom:.7rem}
.kpi .lbl{font-size:.72rem;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.kpi .val{font-size:1.7rem;font-weight:800;letter-spacing:-.02em;margin-top:.15rem}
.kpi .sub{font-size:.78rem;color:var(--muted);margin-top:.15rem}
.glass{background:var(--glass);border:1px solid var(--line);border-radius:20px;padding:1.3rem 1.4rem;backdrop-filter:blur(12px);
  animation:fadeUp .7s var(--ease) both;transition:border-color .4s,transform .4s var(--ease)}
.glass:hover{border-color:rgba(255,255,255,.18)}
.sec{margin:1.8rem 0 .8rem;animation:fadeUp .6s var(--ease) both}
.sec h3{font-size:1.2rem;font-weight:700;letter-spacing:-.01em;margin:0}
.sec p{color:var(--muted);font-size:.86rem;margin:.2rem 0 0}
.sec h3::before{content:"";display:inline-block;width:6px;height:18px;border-radius:4px;background:var(--grad);margin-right:.6rem;vertical-align:-3px}
.chip{display:inline-block;padding:.22rem .7rem;border-radius:99px;font-size:.74rem;font-weight:600;border:1px solid var(--line);background:var(--glass2)}
.mono{font-family:'JetBrains Mono',monospace}

/* ---------- recommendation cards ---------- */
.rec{display:flex;align-items:center;gap:1rem;padding:1rem 1.2rem;margin-bottom:.8rem;border-radius:18px;background:var(--glass);
  border:1px solid var(--line);transition:all .4s var(--ease);animation:fadeUp .7s var(--ease) both}
.rec:hover{transform:translateX(8px) scale(1.01);border-color:rgba(124,92,255,.6);background:rgba(124,92,255,.09);box-shadow:0 14px 34px rgba(0,0,0,.3)}
.rec .rank{width:40px;height:40px;border-radius:12px;background:var(--grad);display:grid;place-items:center;font-weight:800;flex:none}
.rec .nm{font-weight:600;letter-spacing:-.005em}
.rec .meta{font-size:.76rem;color:var(--muted);margin-top:.15rem}
.rec .bar{height:6px;border-radius:6px;background:rgba(255,255,255,.07);margin-top:.5rem;overflow:hidden}
.rec .bar i{display:block;height:100%;border-radius:6px;background:var(--grad);animation:grow 1.2s var(--ease) both}
.rec .score{margin-left:auto;text-align:right;font-weight:700;font-size:1.05rem;flex:none}
.rec .score small{display:block;font-weight:400;color:var(--muted);font-size:.68rem;letter-spacing:.08em;text-transform:uppercase}

/* ---------- segment result ---------- */
.result{position:relative;overflow:hidden;border-radius:24px;padding:2rem;border:1px solid var(--c);
  background:linear-gradient(135deg,color-mix(in srgb,var(--c) 22%,transparent),rgba(255,255,255,.03));
  animation:fadeUp .6s var(--ease) both,glow 3s ease-in-out infinite alternate;}
@keyframes glow{from{box-shadow:0 0 0 rgba(0,0,0,0)}to{box-shadow:0 0 46px color-mix(in srgb,var(--c) 38%,transparent)}}
.result .big{font-size:2.6rem;font-weight:800;letter-spacing:-.03em;color:var(--c)}
.result .ic{font-size:2.6rem;animation:floaty 4s ease-in-out infinite;display:inline-block}
.prob{margin:.55rem 0}
.prob .row{display:flex;justify-content:space-between;font-size:.82rem;margin-bottom:.25rem}
.prob .track{height:8px;border-radius:8px;background:rgba(255,255,255,.07);overflow:hidden}
.prob .track i{display:block;height:100%;border-radius:8px;animation:grow 1.1s var(--ease) both}

/* ---------- widgets ---------- */
.stButton>button{background:var(--grad);color:#fff;border:0;border-radius:14px;padding:.7rem 1.6rem;font-weight:700;letter-spacing:.01em;
  transition:transform .3s var(--ease),box-shadow .3s;box-shadow:0 10px 28px rgba(124,92,255,.38)}
.stButton>button:hover{transform:translateY(-3px) scale(1.02);box-shadow:0 16px 38px rgba(124,92,255,.55);color:#fff;border:0}
.stButton>button:active{transform:scale(.98)}
.stButton>button[kind="secondary"]{background:var(--glass2);border:1px solid var(--line);box-shadow:none}
[data-baseweb="input"],[data-baseweb="select"]>div,.stNumberInput [data-baseweb="input"]{background:var(--glass)!important;border-radius:14px!important;
  border:1px solid var(--line)!important;transition:border-color .3s,box-shadow .3s}
[data-baseweb="input"]:focus-within{border-color:var(--violet)!important;box-shadow:0 0 0 3px rgba(124,92,255,.25)}
.stTabs [data-baseweb="tab-list"]{gap:.4rem;background:var(--glass);padding:.35rem;border-radius:14px;border:1px solid var(--line)}
.stTabs [data-baseweb="tab"]{border-radius:10px;padding:.5rem 1rem;transition:all .3s var(--ease);height:auto}
.stTabs [aria-selected="true"]{background:linear-gradient(120deg,rgba(124,92,255,.4),rgba(34,211,238,.2))!important}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none}
[data-testid="stPlotlyChart"]{background:var(--glass);border:1px solid var(--line);border-radius:20px;padding:0;overflow:hidden;animation:fadeUp .8s var(--ease) both}
[data-testid="stDataFrame"]{border-radius:16px;overflow:hidden;border:1px solid var(--line)}
[data-testid="stMetric"]{background:var(--glass);border:1px solid var(--line);border-radius:16px;padding:.8rem 1rem}
hr{border-color:var(--line)}
::-webkit-scrollbar{width:9px;height:9px}::-webkit-scrollbar-thumb{background:rgba(255,255,255,.14);border-radius:9px}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def html(s: str) -> None:
    """Render raw HTML. Leading whitespace/blank lines are stripped so Markdown never treats it as code."""
    s = re.sub(r"^\s+", "", s, flags=re.M)
    st.markdown(re.sub(r"\n\s*\n", "\n", s), unsafe_allow_html=True)


def hero(tag: str, title: str, text: str) -> None:
    html(f'<div class="hero"><span class="tag">{tag}</span><h1>{title}</h1><p>{text}</p></div>')


def section(title: str, caption: str = "") -> None:
    cap = f"<p>{caption}</p>" if caption else ""
    html(f'<div class="sec"><h3>{title}</h3>{cap}</div>')


def kpi_row(items: list[tuple[str, str, str, str]]) -> None:
    """items: (icon, label, value, sub)"""
    cards = "".join(
        f'<div class="kpi" style="animation-delay:{i * 90}ms"><div class="ico">{ic}</div>'
        f'<div class="lbl">{lb}</div><div class="val">{v}</div><div class="sub">{sub}</div></div>'
        for i, (ic, lb, v, sub) in enumerate(items))
    html(f'<div class="kpis">{cards}</div>')


# --------------------------------------------------------------------------- plotly
_template = go.layout.Template()
_template.layout = go.Layout(
    font=dict(family="Inter, sans-serif", color="#cfd6ee", size=12),
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", colorway=PALETTE,
    xaxis=dict(gridcolor="rgba(255,255,255,.06)", zerolinecolor="rgba(255,255,255,.1)", linecolor="rgba(255,255,255,.1)"),
    yaxis=dict(gridcolor="rgba(255,255,255,.06)", zerolinecolor="rgba(255,255,255,.1)", linecolor="rgba(255,255,255,.1)"),
    legend=dict(bgcolor="rgba(0,0,0,0)"), hoverlabel=dict(bgcolor="#141a33", font_size=12, bordercolor="#7c5cff"),
    margin=dict(l=20, r=20, t=50, b=45), title=dict(font=dict(size=15, color="#fff"), x=0.02),
)
pio.templates["spectrum"] = _template
pio.templates.default = "spectrum"


def plot(fig: go.Figure, height: int = 380, key: str | None = None) -> None:
    """Version-proof plotly_chart (Streamlit renamed use_container_width -> width)."""
    fig.update_layout(height=height, transition=dict(duration=600, easing="cubic-in-out"))
    try:
        st.plotly_chart(fig, width="stretch", key=key, config={"displaylogo": False})
    except (TypeError, st.errors.StreamlitAPIException):
        st.plotly_chart(fig, use_container_width=True, key=key, config={"displaylogo": False})


def fmt_money(x: float) -> str:
    return f"£{x/1e6:,.2f}M" if x >= 1e6 else f"£{x:,.0f}"


def table(df, **kw) -> None:
    """Version-proof st.dataframe stretched to container width."""
    try:
        st.dataframe(df, hide_index=True, width="stretch", **kw)
    except (TypeError, st.errors.StreamlitAPIException):
        st.dataframe(df, hide_index=True, use_container_width=True, **kw)
