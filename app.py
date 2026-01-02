from __future__ import annotations
import duckdb
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

from src.data import generate_gl
from src.detectors import run_all, flag_extreme_amounts
from src.metrics import kpis, vendor_summary

st.set_page_config(page_title="Ops Analytics Dashboard", layout="wide")

st.title("Ops Analytics Dashboard")
st.caption("Anomaly detection on transactional/event data (duplicates, extremes, off-hours, concentration).")

@st.cache_data
def load_data(n: int, seed: int) -> pd.DataFrame:
    return generate_gl(n=n, seed=seed)

with st.sidebar:
    st.header("Data")
    n = st.slider("Number of transactions", 1000, 10000, 3500, step=500)
    seed = st.number_input("Random seed", min_value=1, max_value=9999, value=7, step=1)

    st.divider()
    st.header("Rules")
    threshold = st.number_input("Extreme amount threshold", value=5000, step=500)

df = load_data(n=n, seed=seed).copy()
df["date_time"] = pd.to_datetime(df["date_time"])

con = duckdb.connect(database=":memory:")
con.execute("CREATE TABLE gl AS SELECT * FROM df")

anomalies = run_all(df)

anomalies = pd.concat([
    anomalies[~anomalies["rule"].str.startswith("Extreme amount")],
    flag_extreme_amounts(df, threshold=float(threshold))
], ignore_index=True).drop_duplicates(subset=["txn_id", "rule"]).reset_index(drop=True)

k = kpis(df, anomalies)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Transactions", f"{k['Total transactions']:,}")
c2.metric("Anomalies", f"{k['Anomalies flagged']:,}", f"{k['Anomaly rate']:.1%}")
c3.metric("High severity", f"{k['High severity']:,}")
c4.metric("Unique vendors", f"{k['Unique vendors']:,}")

st.divider()

left, right = st.columns([1.2, 1])

with left:
    st.subheader("Anomalies (filter + export)")
    sev = st.multiselect("Severity", ["High", "Medium", "Low"], default=["High", "Medium"])
    rule = st.multiselect("Rule", sorted(anomalies["rule"].unique().tolist()),
                          default=sorted(anomalies["rule"].unique().tolist()))
    vendor = st.text_input("Vendor contains", "")

    filt = anomalies.copy()
    filt = filt[filt["severity"].isin(sev)]
    filt = filt[filt["rule"].isin(rule)]
    if vendor.strip():
        filt = filt[filt["vendor"].str.contains(vendor.strip(), case=False, na=False)]

    st.dataframe(
        filt.sort_values(["severity", "date_time"]),
        use_container_width=True,
        height=420
    )

    csv = filt.to_csv(index=False).encode("utf-8")
    st.download_button("Download anomalies CSV", data=csv, file_name="anomalies.csv", mime="text/csv")

with right:
    st.subheader("Vendor concentration")
    v = vendor_summary(df).head(12)

    fig = plt.figure()
    plt.plot(v["vendor"], v["txn_count"])
    plt.xticks(rotation=75, ha="right")
    plt.tight_layout()
    st.pyplot(fig)

    st.subheader("Anomalies by rule")
    rule_counts = anomalies["rule"].value_counts().head(8)
    fig2 = plt.figure()
    plt.plot(rule_counts.index, rule_counts.values)
    plt.xticks(rotation=75, ha="right")
    plt.tight_layout()
    st.pyplot(fig2)

st.divider()
st.subheader("SQL sample (DuckDB)")
st.code(
    "SELECT vendor, COUNT(*) AS txn_count, SUM(amount) AS net_amount\n"
    "FROM gl\n"
    "GROUP BY vendor\n"
    "ORDER BY txn_count DESC\n"
    "LIMIT 10;",
    language="sql"
)
st.dataframe(
    con.execute(
        "SELECT vendor, COUNT(*) AS txn_count, SUM(amount) AS net_amount "
        "FROM gl GROUP BY vendor ORDER BY txn_count DESC LIMIT 10"
    ).df(),
    use_container_width=True
)
