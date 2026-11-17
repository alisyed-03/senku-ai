import streamlit as st
import pandas as pd
import plotly.express as px

from agent import ask_senku

# ----------------------------
# Page configuration
# ----------------------------

st.set_page_config(
    page_title="Senku AI",
    page_icon="🧠",
    layout="wide"
)

# ----------------------------
# Sidebar
# ----------------------------

with st.sidebar:
    st.title("🧠 SENKU")
    st.caption("Autonomous AI Data Analyst")

    st.divider()

    st.subheader("Technology")
    st.write("AI: Azure GPT-4.1-mini")
    st.write("Database: SQLite")
    st.write("Analysis: Python + Pandas")
    st.write("Charts: Plotly")

    st.divider()

    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ----------------------------
# Main interface
# ----------------------------

st.title("SENKU")
st.subheader("Your Autonomous AI Data Analyst")

st.write(
    "Ask Senku questions about sales, revenue, "
    "products, and business performance."
)

# ----------------------------
# Session state
# ----------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# ----------------------------
# Render charts from tool data
# ----------------------------

def display_results(tool_history):

    for item in tool_history:
        tool_name = item["tool"]
        result = item["result"]

        if not isinstance(result, list) or not result:
            continue

        df = pd.DataFrame(result)

        with st.expander(
            f"📊 Results: {tool_name}",
            expanded=True
        ):

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            if tool_name == "analyze_revenue":

                category = (
                    "product"
                    if "product" in df.columns
                    else "region"
                )

                fig = px.bar(
                    df,
                    x=category,
                    y="total_revenue",
                    title=f"Revenue by {category.title()}",
                    text_auto=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            elif tool_name == "compare_months":

                fig = px.bar(
                    df,
                    x="month",
                    y="total_revenue",
                    title="Monthly Revenue Comparison",
                    text_auto=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

# ----------------------------
# Display chat history
# ----------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("tool_history"):
            display_results(message["tool_history"])

# ----------------------------
# Chat input
# ----------------------------

question = st.chat_input(
    "Ask Senku about your sales data..."
)

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        try:
            with st.spinner("Senku is analyzing your data..."):
                answer, tool_history = ask_senku(question)

            st.markdown(answer)

            display_results(tool_history)

            with st.expander("🔧 Agent Tool Execution"):
                st.json(tool_history)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "tool_history": tool_history
            })

        except Exception as error:
            st.error("Senku encountered an error.")
            st.exception(error)
