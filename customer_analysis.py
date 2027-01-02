"""Customer contribution, repeat purchase, and RFM analysis."""

import numpy as np
import pandas as pd


def customer_summary(data: pd.DataFrame) -> pd.DataFrame:
    """Summarize customer revenue, orders, and first/last purchase dates."""
    if data.empty:
        return pd.DataFrame(
            columns=[
                "customer_id",
                "customer_name",
                "revenue",
                "orders",
                "first_order",
                "last_order",
                "customer_type",
            ]
        )
    result = (
        data.groupby("customer_id", as_index=False)
        .agg(
            customer_name=("customer_name", "first"),
            revenue=("revenue", "sum"),
            orders=("order_id", "nunique"),
            first_order=("order_date", "min"),
            last_order=("order_date", "max"),
        )
    )
    result["customer_type"] = result["orders"].map(
        lambda count: "Returning" if count > 1 else "New / one-time"
    )
    return result.sort_values("revenue", ascending=False)


def rfm_segments(data: pd.DataFrame) -> pd.DataFrame | None:
    """Build simple RFM scores when at least three customers are present."""
    customers = customer_summary(data)
    if len(customers) < 3:
        return None
    as_of = data["order_date"].max().normalize() + pd.Timedelta(days=1)
    customers["recency_days"] = (
        as_of - customers["last_order"].dt.normalize()
    ).dt.days
    customers["recency_score"] = np.ceil(
        customers["recency_days"].rank(method="average", ascending=False, pct=True) * 4
    ).clip(1, 4).astype(int)
    customers["frequency_score"] = (
        np.ceil(customers["orders"].rank(method="average", pct=True) * 4)
        .clip(1, 4)
        .astype(int)
    )
    customers["monetary_score"] = (
        np.ceil(customers["revenue"].rank(method="average", pct=True) * 4)
        .clip(1, 4)
        .astype(int)
    )
    customers["rfm_score"] = (
        customers["recency_score"]
        + customers["frequency_score"]
        + customers["monetary_score"]
    )
    customers["segment"] = pd.cut(
        customers["rfm_score"],
        bins=[0, 5, 7, 9, 12],
        labels=["At risk", "Potential", "Loyal", "High value"],
        include_lowest=True,
    ).astype("string")
    return customers
