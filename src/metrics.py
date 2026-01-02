from __future__ import annotations
import pandas as pd

def kpis(df: pd.DataFrame, anomalies: pd.DataFrame) -> dict:
    total = len(df)
    total_amt = float(df["amount"].sum())
    vendors = int(df["vendor"].nunique())

    anomaly_count = int(len(anomalies))
    anomaly_rate = (anomaly_count / total) if total else 0.0

    high = int((anomalies["severity"] == "High").sum()) if anomaly_count else 0
    medium = int((anomalies["severity"] == "Medium").sum()) if anomaly_count else 0

    return {
        "Total transactions": total,
        "Total amount (net)": total_amt,
        "Unique vendors": vendors,
        "Anomalies flagged": anomaly_count,
        "Anomaly rate": anomaly_rate,
        "High severity": high,
        "Medium severity": medium,
    }

def vendor_summary(df: pd.DataFrame) -> pd.DataFrame:
    grp = df.groupby("vendor", as_index=False).agg(
        txn_count=("txn_id", "count"),
        net_amount=("amount", "sum"),
        avg_amount=("amount", "mean"),
        max_abs_amount=("amount", lambda s: float(s.abs().max())),
    )
    return grp.sort_values("txn_count", ascending=False).reset_index(drop=True)
