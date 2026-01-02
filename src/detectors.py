from __future__ import annotations
import pandas as pd

def flag_duplicate_invoices(df: pd.DataFrame) -> pd.DataFrame:
    key = ["vendor", "invoice_id", "amount"]
    dup = df.duplicated(subset=key, keep=False)
    out = df.loc[dup].copy()
    out["rule"] = "Duplicate record (vendor+invoice+amount)"
    out["severity"] = "High"
    return out

def flag_extreme_amounts(df: pd.DataFrame, threshold: float = 5000.0) -> pd.DataFrame:
    out = df.loc[df["amount"].abs() >= threshold].copy()
    out["rule"] = f"Extreme amount (>= {threshold:,.0f})"
    out["severity"] = "High"
    return out

def flag_off_hours(df: pd.DataFrame, start_hour: int = 7, end_hour: int = 20) -> pd.DataFrame:
    dt = pd.to_datetime(df["date_time"])
    hours = dt.dt.hour
    out = df.loc[(hours < start_hour) | (hours >= end_hour)].copy()
    out["rule"] = f"Off-hours activity (<{start_hour} or >= {end_hour})"
    out["severity"] = "Medium"
    return out

def flag_vendor_concentration(df: pd.DataFrame, top_n: int = 1, pct_threshold: float = 0.18) -> pd.DataFrame:
    counts = df["vendor"].value_counts(normalize=True)
    if counts.empty:
        return df.iloc[0:0].copy()

    top_vendors = counts.head(top_n)
    flagged = []
    for vendor, pct in top_vendors.items():
        if pct >= pct_threshold:
            out = df.loc[df["vendor"] == vendor].copy()
            out["rule"] = f"Entity concentration: {vendor} = {pct:.1%} of transactions"
            out["severity"] = "Medium"
            flagged.append(out)

    return pd.concat(flagged, ignore_index=True) if flagged else df.iloc[0:0].copy()

def run_all(df: pd.DataFrame) -> pd.DataFrame:
    frames = [
        flag_duplicate_invoices(df),
        flag_extreme_amounts(df),
        flag_off_hours(df),
        flag_vendor_concentration(df),
    ]
    anomalies = pd.concat(frames, ignore_index=True)
    anomalies = anomalies.drop_duplicates(subset=["txn_id", "rule"])

    sev_order = {"High": 0, "Medium": 1, "Low": 2}
    anomalies["sev_rank"] = anomalies["severity"].map(sev_order).fillna(9).astype(int)

    return (
        anomalies.sort_values(["sev_rank", "date_time"])
        .drop(columns=["sev_rank"])
        .reset_index(drop=True)
    )
