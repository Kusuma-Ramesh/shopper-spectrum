"""Step 4.1 — RFM feature engineering."""
from __future__ import annotations

import pandas as pd


def build_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """Recency (days), Frequency (#invoices), Monetary (total spend) per customer."""
    snapshot = df["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = df.groupby("CustomerID").agg(
        Recency=("InvoiceDate", lambda s: (snapshot - s.max()).days),
        Frequency=("InvoiceNo", "nunique"),
        Monetary=("TotalPrice", "sum"),
    )
    rfm["Monetary"] = rfm["Monetary"].round(2)
    return rfm.reset_index()
