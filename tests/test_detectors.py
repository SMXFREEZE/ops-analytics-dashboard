import pandas as pd
from src.detectors import flag_duplicate_invoices, flag_extreme_amounts, flag_off_hours

def test_duplicate_invoices_flags():
    df = pd.DataFrame([
        {"txn_id":"T1","date_time":"2025-01-01 10:00","vendor":"A","invoice_id":"X","amount":100},
        {"txn_id":"T2","date_time":"2025-01-01 11:00","vendor":"A","invoice_id":"X","amount":100},
        {"txn_id":"T3","date_time":"2025-01-01 12:00","vendor":"A","invoice_id":"Y","amount":100},
    ])
    out = flag_duplicate_invoices(df)
    assert len(out) == 2

def test_extreme_amounts_flags():
    df = pd.DataFrame([
        {"txn_id":"T1","date_time":"2025-01-01 10:00","vendor":"A","invoice_id":"X","amount":6000},
        {"txn_id":"T2","date_time":"2025-01-01 11:00","vendor":"B","invoice_id":"Y","amount":4999},
    ])
    out = flag_extreme_amounts(df, threshold=5000)
    assert len(out) == 1

def test_off_hours_flags():
    df = pd.DataFrame([
        {"txn_id":"T1","date_time":"2025-01-01 02:00","vendor":"A","invoice_id":"X","amount":100},
        {"txn_id":"T2","date_time":"2025-01-01 10:00","vendor":"B","invoice_id":"Y","amount":100},
    ])
    out = flag_off_hours(df, start_hour=7, end_hour=20)
    assert len(out) == 1
