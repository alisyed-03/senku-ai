"""Senku sales intelligence workspace."""
import logging
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from agent import ask_senku
from cloud_storage import download_sales
from tools.analytics import DB_PATH, get_sales_summary

st.set_page_config(page_title="Senku | Sales intelligence", page_icon="✳", layout="wide")


@st.cache_resource
def initialize_senku_data():
    db_path = Path(__file__).resolve().parent / "data" / "sales.db"

    if not db_path.exists():
        download_sales()

    return True


try:
    initialize_senku_data()
except Exception as error:
    st.error("Unable to initialize Senku's cloud dataset.")
    st.exception(error)
    st.stop()

# Taste skill's forest-pale-lime palette and Geist pairing, adapted to Streamlit.
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500&display=swap');
:root { --p-bg:#0f1f10; --p-surface:#162a17; --p-ink:#ffffff; --p-muted:#9aa39a; --p-accent:#c6f19d; --p-accent-ink:#0f1f10; --p-action:#c6f19d; --p-action-ink:#0f1f10; --p-inv-bg:#ffffff; --p-inv-surface:#ecedec; --p-inv-ink:#0f1f10; --p-inv-muted:#606c60; --p-inv-accent:#0f1f10; --p-inv-accent-ink:#ffffff; --p-inv-action:#0f1f10; --p-inv-action-ink:#ffffff; --font-display:"Geist",system-ui,sans-serif; --font-text:"Geist",system-ui,sans-serif; --font-mono:"Geist Mono",monospace; --display-weight:500; --display-tracking:-.035em; --display-tracking-xl:-.045em; }
html,body,[data-testid="stApp"] { background:var(--p-bg); color:white; font-family:var(--font-text); }
[data-testid="stHeader"] { background:var(--p-bg); }
[data-testid="stMainBlockContainer"] { max-width:1200px; padding:3.5rem 3rem 2rem; }
[data-testid="stSidebar"] { background:#0b170c; border-right:1px solid #2c3d2c; }
[data-testid="stSidebarUserContent"] { padding:2rem 1.5rem; }
h1,h2,h3,p,label,[data-testid="stMarkdownContainer"] { color:white; font-family:var(--font-text); }
h1 { font-weight:500 !important; font-size:clamp(2.3rem,4vw,3.5rem) !important; letter-spacing:-.045em; line-height:1.1 !important; }
h2 { font-size:1.25rem !important; font-weight:500 !important; letter-spacing:-.025em; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color:#a7b5a5; }
.wordmark { font-size:1.8rem; font-weight:600; letter-spacing:-.07em; }
.wordmark span { color:#c6f19d; margin-right:.5rem; }
.eyebrow,.side-label { font:400 .8rem var(--font-mono); color:#a7b5a5; }
.eyebrow { margin-bottom:1.3rem; }
.intro { color:#b8c6b5; max-width:580px; font-size:1.05rem; line-height:1.7; margin:.5rem 0 1.7rem; }
.connection { color:#c6f19d; font-size:.85rem; }
.side-note { color:#a7b5a5; font-size:.9rem; line-height:1.7; }
hr { border-color:#2c3d2c !important; margin:1.5rem 0 !important; }
[data-testid="stMetric"] { background:#162a17; border:1px solid #304331; padding:1.2rem; border-radius:12px; }
[data-testid="stMetricLabel"] p { color:#b8c6b5 !important; font-size:.8rem; }
[data-testid="stMetricValue"] { color:#f4f8ef; font-family:var(--font-mono); font-size:clamp(1.4rem,2.1vw,2rem); letter-spacing:-.045em; }
[data-testid="stButton"] button { background:#162a17; color:#edf4e8; border:1px solid #3c503b; border-radius:8px; min-height:46px; transition:transform 150ms ease-out,background 150ms ease-out; }
[data-testid="stButton"] button p { color:inherit; font-size:.9rem; }
[data-testid="stButton"] button:hover { color:#c6f19d; background:#203b20; border-color:#c6f19d; transform:translateY(-1px); }
[data-testid="stButton"] button:active { transform:translateY(1px) scale(.985); }
button:focus-visible,textarea:focus-visible { outline:2px solid #c6f19d !important; outline-offset:3px; }
[data-testid="stBottom"],[data-testid="stBottom"] > div { background:#0f1f10; }
[data-testid="stChatInput"] { border:1px solid #536c4c; border-radius:12px; background:#162a17; }
[data-testid="stChatInput"] textarea { color:white; caret-color:#c6f19d; }
[data-testid="stChatInput"] textarea::placeholder { color:#a7b5a5; }
[data-testid="stChatInputSubmitButton"] { color:#c6f19d; }
[data-testid="stChatMessage"] { background:#162a17; border:1px solid #304331; border-radius:12px; padding:1.3rem; }
[data-testid="stChatMessageAvatarAssistant"] { background:#c6f19d; color:#0f1f10; }
[data-testid="stChatMessageAvatarUser"] { background:#344b33; color:white; }
[data-testid="stExpander"] { background:#122314; border-color:#304331; border-radius:8px; }
.workspace-intro { animation:enter-workspace 600ms ease-out both; }
@keyframes enter-workspace { from { opacity:.5; transform:translateY(12px); } to { opacity:1; transform:translateY(0); } }
@media(max-width:768px) { [data-testid="stMainBlockContainer"] { padding:2rem 1.1rem 1rem; } }
@media(prefers-reduced-motion:reduce) { *,*::before,*::after { animation:none !important; transition:none !important; } }
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []


def sales_snapshot():
    """Read real figures without creating a database when it is missing."""
    if not DB_PATH.is_file():
        return None
    try:
        rows = get_sales_summary()
        return rows[0] if rows and rows[0]["total_transactions"] else None
    except Exception:
        logging.getLogger(__name__).exception("Could not load sales snapshot")
        return None


def display_results(tool_history, message_index):
    titles = {"analyze_revenue": "Revenue breakdown", "compare_months": "Monthly comparison", "get_sales_summary": "Sales summary"}
    for result_index, item in enumerate(tool_history):
        tool_name, result = item["tool"], item["result"]
        if not isinstance(result, list) or not result:
            continue
        df = pd.DataFrame(result)
        with st.expander(titles.get(tool_name, "Analysis results"), expanded=True):
            if tool_name in ("analyze_revenue", "compare_months"):
                category = "month" if tool_name == "compare_months" else ("product" if "product" in df.columns else "region")
                if category in df.columns and "total_revenue" in df.columns:
                    fig = px.bar(df, x=category, y="total_revenue", title=f"Revenue by {category}")
                    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family="Geist, sans-serif", color="#b8c6b5"), margin=dict(l=10,r=10,t=45,b=10), height=330, showlegend=False, title_font=dict(size=16,color="#ffffff"), yaxis=dict(gridcolor="#304331",title=None,tickformat=",.0f"), xaxis=dict(title=None), bargap=.4)
                    fig.update_traces(marker_color="#c6f19d", hovertemplate="%{x}<br>Revenue: %{y:,.2f}<extra></extra>")
                    st.plotly_chart(
                        fig,
                        width="stretch",
                        key=f"chart_{message_index}_{result_index}",
                    )
            st.dataframe(df, width="stretch", hide_index=True)


snapshot = sales_snapshot()
with st.sidebar:
    st.markdown('<div class="wordmark"><span>✳</span>senku</div>', unsafe_allow_html=True)
    st.caption("Sales intelligence workspace")
    st.divider()
    if st.button("Start new analysis", width="stretch"):
        st.session_state.messages = []
        st.rerun()
    st.markdown('<p class="side-label">Workspace</p>', unsafe_allow_html=True)
    st.markdown("**Retail sales**")
    st.caption("Revenue · Products · Regions")
    st.divider()
    st.markdown('<p class="side-label">Data source</p>', unsafe_allow_html=True)
    if snapshot:
        st.markdown('<div class="connection">● Sales database available</div>', unsafe_allow_html=True)
        st.caption(f"{snapshot['total_transactions']:,} transactions")
        st.caption(f"{snapshot['first_sale']} → {snapshot['last_sale']}")
    else:
        st.caption("Sales data unavailable")
    st.divider()
    st.markdown('<p class="side-note">Senku queries your sales data to answer questions. Open the results behind each answer to inspect the numbers.</p>', unsafe_allow_html=True)
    with st.expander("About Senku"):
        st.caption("Azure OpenAI · SQLite · Pandas · Plotly")
        st.caption("Analyze products, regions, monthly revenue, and overall sales statistics.")

st.markdown('<div class="eyebrow">Senku / Sales analysis</div>', unsafe_allow_html=True)
st.markdown('<div class="workspace-intro"><h1>AI analysis for retail sales.</h1><p class="intro">Ask about revenue, compare months, or find your strongest products. Senku brings the numbers into the conversation.</p></div>', unsafe_allow_html=True)
if snapshot:
    values = (f"{snapshot['total_revenue']:,.2f}", f"{snapshot['total_transactions']:,}", f"{snapshot['total_units_sold']:,}", f"{snapshot['average_order_revenue']:,.2f}")
    for column, label, value in zip(st.columns(4), ("Total revenue", "Transactions", "Units sold", "Avg. order revenue"), values):
        column.metric(label, value)
    st.caption("All available sales · Revenue shown in source data units")
else:
    st.info("Sales data is unavailable. Initialize the sales database to see your workspace overview.")

st.divider()
question = None
if not st.session_state.messages:
    st.subheader("Start with a question")
    st.caption("Choose a starting point, or write your own question below.")
    prompts = [("Find top products", "Which products generate the most revenue?"), ("Compare regions", "Compare total revenue across regions."), ("Get sales summary", "Give me a summary of overall sales performance.")]
    for column, (label, prompt) in zip(st.columns(3), prompts):
        if column.button(label, width="stretch"):
            question = prompt
else:
    st.subheader("Your analysis")

for message_index, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"], avatar="✳" if message["role"] == "assistant" else None):
        st.markdown(message["content"])
        if message.get("tool_history"):
            display_results(message["tool_history"], message_index)
            with st.expander("View analysis steps"):
                st.json(message["tool_history"])

question = st.chat_input("Ask about revenue, products, regions, or monthly performance…") or question
if question:
    # Capture history before adding the new question
    previous_messages = st.session_state.messages.copy()

    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant", avatar="✳"):
        try:
            with st.spinner("Querying your sales data…"):
                answer, tool_history = ask_senku(
                    question,
                    chat_history=previous_messages
                )
            st.session_state.messages.append({"role": "assistant", "content": answer, "tool_history": tool_history})
            st.rerun()
        except Exception:
            logging.getLogger(__name__).exception("Senku analysis failed")
            error_message = "Senku could not complete this analysis. Check your connection and Azure configuration, then submit your question again."
            st.error(error_message)
            st.session_state.messages.append({"role": "assistant", "content": error_message})
