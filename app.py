import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Agentic Ops Dashboard", layout="wide")
st.title("🤖 Agentic SLA & AHT Dashboard")

st.write("Upload an Excel/CSV report → the agent will analyze and generate insights.")

file = st.file_uploader("Upload file", type=["xlsx", "csv"])

def find_col(cols, keywords):
    for c in cols:
        lc = c.lower()
        if any(k in lc for k in keywords):
            return c
    return None

if file:
    if file.name.endswith(".csv"):
        df = pd.read_csv(file)
    else:
        df = pd.read_excel(file)

    # Clean column names
    df.columns = [str(c).strip() for c in df.columns]

    st.subheader("📄 Preview")
    st.dataframe(df.head(20))

    # Try to auto-detect columns
    date_col = find_col(df.columns, ["date", "day"])
    sla_col  = find_col(df.columns, ["sla"])
    aht_col  = find_col(df.columns, ["aht"])

    # Convert to numeric if needed
    for col in [sla_col, aht_col]:
        if col and not np.issubdtype(df[col].dtype, np.number):
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # ---- Charts
    st.subheader("📊 Trends")
    c1, c2 = st.columns(2)

    with c1:
        if sla_col:
            st.line_chart(df[sla_col])
        else:
            st.info("No SLA column detected")

    with c2:
        if aht_col:
            st.line_chart(df[aht_col])
        else:
            st.info("No AHT column detected")

    # ---- Basic aggregations
    st.subheader("📦 Numeric Overview")
    num_cols = df.select_dtypes(include="number").columns
    if len(num_cols):
        st.bar_chart(df[num_cols].sum())
    else:
        st.info("No numeric columns to summarize")

    # ---- Agentic Insights (rule-based now; easy to upgrade to LLM)
    st.subheader("🧠 AI Insights (Agent Output)")
    insights = []

    if sla_col:
        avg_sla = df[sla_col].mean()
        max_sla = df[sla_col].max()
        min_sla = df[sla_col].min()
        insights += [
            f"📌 Average SLA: {avg_sla:.2f}",
            f"⚠️ Peak SLA observed: {max_sla:.2f}",
            f"📉 Best SLA observed: {min_sla:.2f}",
        ]

    if aht_col:
        avg_aht = df[aht_col].mean()
        max_aht = df[aht_col].max()
        insights += [
            f"📌 Average AHT: {avg_aht:.2f}",
            f"⚠️ Highest AHT spike: {max_aht:.2f}",
        ]

    if sla_col and aht_col:
        corr = df[[sla_col, aht_col]].corr().iloc[0, 1]
        insights.append(f"🔗 SLA–AHT correlation: {corr:.2f}")
        if corr > 0.5:
            insights.append("🚨 Strong correlation: AHT likely driving SLA delays")

    if not insights:
        insights = ["Upload a file with SLA/AHT columns to see insights"]

    for i in insights:
        st.write(i)

    # ---- Agent Summary
    st.subheader("🤖 Agent Summary")
    st.success(
        "The agent analyzed your data, highlighted SLA/AHT trends, detected spikes, "
        "and inferred potential drivers. Next step: investigate high-AHT periods and exceptions."
    )
