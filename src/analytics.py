"""Pre-computes every aggregate the dashboard needs, so the app starts instantly."""
from __future__ import annotations

import pandas as pd


def build_analytics(df: pd.DataFrame, rfm: pd.DataFrame, funnel, quality: dict) -> dict:
    inv = df.groupby("InvoiceNo").agg(Date=("InvoiceDate", "first"), Amount=("TotalPrice", "sum"),
                                      Country=("Country", "first"), Customer=("CustomerID", "first"))
    daily = df.set_index("InvoiceDate").resample("D").agg({"TotalPrice": "sum"})
    daily["Orders"] = inv.set_index("Date").resample("D")["Amount"].count()
    daily = daily.rename(columns={"TotalPrice": "Revenue"}).reset_index()

    country = df.groupby("Country").agg(Revenue=("TotalPrice", "sum"), Transactions=("InvoiceNo", "nunique"),
                                        Customers=("CustomerID", "nunique"), Units=("Quantity", "sum")
                                        ).sort_values("Transactions", ascending=False).reset_index()

    prod = df.groupby("Description").agg(Quantity=("Quantity", "sum"), Revenue=("TotalPrice", "sum"),
                                         Buyers=("CustomerID", "nunique")).reset_index()

    hours = df.assign(Day=df["InvoiceDate"].dt.day_name(), Hour=df["InvoiceDate"].dt.hour)
    heat = hours.groupby(["Day", "Hour"])["InvoiceNo"].nunique().unstack(fill_value=0)
    heat = heat.reindex(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])

    return dict(
        kpis=dict(revenue=float(df["TotalPrice"].sum()), orders=int(df["InvoiceNo"].nunique()),
                  customers=int(df["CustomerID"].nunique()), products=int(df["Description"].nunique()),
                  aov=float(inv["Amount"].mean()), countries=int(df["Country"].nunique()),
                  start=df["InvoiceDate"].min(), end=df["InvoiceDate"].max()),
        funnel=funnel, quality=quality, daily=daily, country=country, products=prod,
        invoice_amounts=inv["Amount"].reset_index(drop=True), heat=heat,
        rfm=rfm,
    )
