"""Independent SHED consumer insights dashboard."""
from pathlib import Path
import sys
import streamlit as st

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
from dashboard.data import load_outputs
from dashboard import views

st.set_page_config(page_title='U.S. Consumer Insights',page_icon=None,layout='wide',initial_sidebar_state='expanded')
st.markdown('''<style>
:root { --ink:#172c45; --muted:#536878; --teal:#087c83; --line:#dce6ea; }
.stApp { background:#f7f9fa; color:var(--ink); }
[data-testid="stSidebar"] { background:#142b42; }
[data-testid="stSidebar"] * { color:#eef5f7 !important; }
[data-testid="stSidebar"] [role="radiogroup"] label { padding:.42rem .3rem; border-bottom:1px solid #31485c; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color:#c5d8de !important; }
.block-container { max-width:1440px; padding-top:2.6rem; padding-bottom:4rem; }
h1,h2,h3 { color:var(--ink); letter-spacing:-.025em; }
h1 { font-size:2.25rem !important; font-weight:700 !important; line-height:1.15 !important; }
h2 { font-size:1.35rem !important; margin-top:1.4rem !important; }
h3 { font-size:1.14rem !important; }
.lede { max-width:70ch; font-size:1.05rem; line-height:1.55; color:#455c6e; margin:.3rem 0 1.2rem; }
.source-line { font-size:.875rem; font-weight:700; letter-spacing:.03em; color:#426574; padding:.9rem 0; border-top:1px solid var(--line); border-bottom:1px solid var(--line); margin:1.2rem 0 1.5rem; }
.main label, .main label p { color:#344b5e !important; }
.main p { text-wrap:pretty; }
[data-testid="stMetric"] { padding:.6rem 0 1rem; border-bottom:1px solid var(--line); }
[data-testid="stMetricValue"] { color:var(--ink); font-variant-numeric:tabular-nums; }
[data-testid="stMetricLabel"] { color:#455c6e; }
[data-testid="stCaptionContainer"] { color:#4d6172 !important; opacity:1 !important; }
[data-testid="stMain"] [data-testid="stCaptionContainer"] p { color:#4d6172 !important; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { color:#c5d8de !important; }
.research-note { background:#fff7e8; border:1px solid #e8d6b1; color:#614714; padding:1rem 1.1rem; line-height:1.55; margin:1.5rem 0; }
div[data-testid="stDataFrame"] { border:1px solid var(--line); }
.table-scroll { overflow-x:auto; max-width:100%; margin:.5rem 0 1rem; }
.research-table { border-collapse:collapse; width:100%; font-size:.88rem; color:#172c45; }
.research-table th, .research-table td { text-align:left; padding:.55rem .65rem; border-bottom:1px solid #dce6ea; white-space:nowrap; }
.research-table th { background:#e9f0f2; font-weight:600; }
.main code { color:#172c45 !important; background:#e9f0f2 !important; }
:focus-visible { outline:3px solid #b4752d !important; outline-offset:3px !important; }
@media(max-width:700px) { .block-container { padding-top:1.5rem; } h1 { font-size:1.8rem !important; } .source-line { line-height:1.7; } [data-testid="stMetric"] { padding:.2rem 0 .5rem; } }
</style>''',unsafe_allow_html=True)

PAGES={'Executive overview':views.overview,'Spending & inflation':views.spending,'Purchase behavior':views.purchase,
       'Payment insights':views.payments,'Advanced analytics':views.advanced,'Business implications':views.implications,
       'Methodology & trust':views.methodology}
with st.sidebar:
    st.markdown('### Consumer Insights')
    st.caption('U.S. research · SHED 2025')
    page=st.radio('Research navigation',list(PAGES),label_visibility='collapsed')
    st.divider()
    st.caption('Independent portfolio research\n\nData: Federal Reserve · 2025')
try:
    data=load_outputs()
    PAGES[page](data)
except (FileNotFoundError,ValueError,KeyError) as error:
    st.error(f'The research view could not be loaded: {error}')
    st.info('Check that approved aggregate files exist and rerun the documented research scripts. No respondent-level data is needed to view this app.')
