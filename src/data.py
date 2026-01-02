from __future__ import annotations
import random
from datetime import datetime, timedelta
import pandas as pd

VENDORS = [
    "NORTHSTAR SUPPLY", "METRO LOGISTICS", "ALPHA CONSULTING", "BLUE OCEAN MEDIA",
    "OMEGA PARTS", "GAMMA SERVICES", "DELTA TECH", "QUARTZ OFFICE", "RIVERFOAM INC"
]

ACCOUNTS = [
    ("6100", "Office Supplies"),
    ("6200", "Travel & Meals"),
    ("6300", "Software Subscriptions"),
    ("6400", "Professional Fees"),
    ("6500", "Repairs & Maintenance"),
    ("4100", "Revenue"),
]

def generate_gl(n: int = 3500, seed: int = 7) -> pd.DataFrame:
    random.seed(seed)
    base = datetime.now() - timedelta(days=180)

    rows = []
    for i in range(n):
        dt = base + timedelta(
            days=random.randint(0, 179),
            hours=random.randint(8, 18),
            minutes=random.randint(0, 59),
        )
        vendor = random.choice(VENDORS)
        acc, acc_name = random.choice(ACCOUNTS)

        amount = round(abs(random.gauss(250, 180)) + 20, 2)
        if acc == "4100" and random.random() < 0.75:
            amount *= -1

        invoice = f"INV-{random.randint(10000, 99999)}"
        desc = f"{acc_name} - {vendor}"

        rows.append({
            "txn_id": f"T{i+1:06d}",
            "date_time": dt,
            "vendor": vendor,
            "account": acc,
            "account_name": acc_name,
            "amount": amount,
            "currency": "CAD",
            "invoice_id": invoice,
            "description": desc,
            "created_by": random.choice(["ap_clerk_1", "ap_clerk_2", "finance_mgr"]),
        })

    df = pd.DataFrame(rows)
    df = inject_anomalies(df, seed=seed)
    return df.sort_values("date_time").reset_index(drop=True)

def inject_anomalies(df: pd.DataFrame, seed: int = 7) -> pd.DataFrame:
    random.seed(seed + 99)
    df = df.copy()

    for _ in range(18):
        idx = random.randint(0, len(df) - 1)
        dup = df.iloc[idx].copy()
        dup["txn_id"] = f"T{random.randint(900000, 999999)}"
        df = pd.concat([df, dup.to_frame().T], ignore_index=True)

    for _ in range(12):
        idx = random.randint(0, len(df) - 1)
        df.loc[idx, "amount"] = round(random.choice([8500, 12000, 15000, -14000]), 2)

    for _ in range(15):
        idx = random.randint(0, len(df) - 1)
        dt = pd.to_datetime(df.loc[idx, "date_time"])
        df.loc[idx, "date_time"] = dt.replace(
            hour=random.choice([0, 1, 2, 3, 23]),
            minute=random.randint(0, 59),
        )

    suspect_vendor = "OMEGA PARTS"
    for _ in range(20):
        idx = random.randint(0, len(df) - 1)
        df.loc[idx, "vendor"] = suspect_vendor
        df.loc[idx, "amount"] = round(abs(random.gauss(900, 250)) + 100, 2)

    return df
