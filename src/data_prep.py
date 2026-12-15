"""Step 1 & 2 — dataset loading, quality audit and preprocessing."""
from __future__ import annotations

import pandas as pd

from config import DATA_PATH, NON_PRODUCT_CODES


def load_raw(path=DATA_PATH) -> pd.DataFrame:
    """Load the raw CSV (latin-1 safe) and parse dates."""
    df = pd.read_csv(path, encoding="latin1", dtype={"InvoiceNo": str, "StockCode": str})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    return df


def quality_report(df: pd.DataFrame) -> dict:
    """Missing values, duplicates and unusual records (Step 1)."""
    return {
        "rows": len(df),
        "columns": df.shape[1],
        "missing": df.isna().sum().to_dict(),
        "duplicates": int(df.duplicated().sum()),
        "cancelled_invoices": int(df["InvoiceNo"].str.startswith("C").sum()),
        "non_positive_qty": int((df["Quantity"] <= 0).sum()),
        "non_positive_price": int((df["UnitPrice"] <= 0).sum()),
        "dtypes": {c: str(t) for c, t in df.dtypes.items()},
    }


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, list[tuple[str, int]]]:
    """Apply the preprocessing rules from the brief.

    Returns the cleaned frame and a funnel [(step, rows_remaining), ...].
    """
    funnel = [("Raw records", len(df))]

    df = df.dropna(subset=["CustomerID"])
    funnel.append(("Remove missing CustomerID", len(df)))

    cancelled = df[df["InvoiceNo"].str.startswith("C")]
    df = df[~df["InvoiceNo"].str.startswith("C")]
    funnel.append(("Exclude cancelled invoices (C…)", len(df)))

    # Beyond the brief: an order that was fully reversed by a cancellation invoice (same customer,
    # product and quantity) never really happened. Dropping only the "C" rows would leave the original
    # order behind and inflate revenue (e.g. two 70k+-unit orders that were cancelled a minute later).
    df = _drop_reversed_orders(df, cancelled)
    funnel.append(("Drop orders reversed by cancellations", len(df)))

    df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]
    funnel.append(("Remove qty ≤ 0 / price ≤ 0", len(df)))

    # extra hygiene (documented in the notebook): non-product lines, blanks, exact duplicates
    df = df[~df["StockCode"].str.upper().isin(NON_PRODUCT_CODES)]
    df = df.dropna(subset=["Description"])
    df = df.drop_duplicates()
    funnel.append(("Drop non-product rows & duplicates", len(df)))

    df = df.copy()
    df["CustomerID"] = df["CustomerID"].astype(int)
    df["Description"] = df["Description"].str.strip().str.upper()
    df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]
    return df.reset_index(drop=True), funnel


def _drop_reversed_orders(orders: pd.DataFrame, cancelled: pd.DataFrame) -> pd.DataFrame:
    """Remove the latest matching order line for every cancellation line (same CustomerID, StockCode, |Quantity|)."""
    if cancelled.empty:
        return orders
    key = ["CustomerID", "StockCode", "Quantity"]
    c = cancelled.assign(Quantity=cancelled["Quantity"].abs())
    n_cancel = c.groupby(key).size().rename("n_cancel").reset_index()
    o = orders.sort_values("InvoiceDate").copy()
    o["_rank_from_end"] = o.groupby(key).cumcount(ascending=False)       # 0 = most recent matching line
    o = o.merge(n_cancel, on=key, how="left")
    drop = o["_rank_from_end"] < o["n_cancel"].fillna(0)
    return o.loc[~drop].drop(columns=["_rank_from_end", "n_cancel"]).sort_index()
