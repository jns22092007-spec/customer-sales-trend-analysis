"""Sales, product, regional, channel, and forecast calculations."""

import pandas as pd


def monthly_sales(data: pd.DataFrame) -> pd.DataFrame:
    """Return calendar-month revenue, order count, quantity, and growth."""
    monthly = (
        data.assign(month=data["order_date"].dt.to_period("M").dt.to_timestamp())
        .groupby("month", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "nunique"),
            quantity=("quantity", "sum"),
        )
    )
    if monthly.empty:
        return monthly.assign(growth_pct=pd.Series(dtype=float))

    calendar = pd.date_range(monthly["month"].min(), monthly["month"].max(), freq="MS")
    monthly = monthly.set_index("month").reindex(calendar, fill_value=0)
    monthly.index.name = "month"
    monthly = monthly.reset_index()
    previous_revenue = monthly["revenue"].shift(1)
    monthly["growth_pct"] = (
        (monthly["revenue"] - previous_revenue)
        .div(previous_revenue)
        .where(previous_revenue.ne(0))
        * 100
    )
    return monthly


def calculate_kpis(data: pd.DataFrame) -> dict[str, object]:
    """Calculate summary metrics from the currently selected records."""
    if data.empty:
        return {
            "revenue": 0.0,
            "orders": 0,
            "customers": 0,
            "average_order_value": 0.0,
            "quantity": 0.0,
            "top_product": None,
            "top_region": None,
            "monthly_growth_pct": None,
        }

    order_revenue = data.groupby("order_id")["revenue"].sum()
    product_revenue = data.groupby("product")["revenue"].sum().sort_values(
        ascending=False
    )
    region_revenue = data.groupby("region")["revenue"].sum().sort_values(
        ascending=False
    )
    monthly = monthly_sales(data)
    valid_growth = monthly["growth_pct"].dropna()
    return {
        "revenue": float(data["revenue"].sum()),
        "orders": int(data["order_id"].nunique()),
        "customers": int(data["customer_id"].nunique()),
        "average_order_value": float(order_revenue.mean()) if len(order_revenue) else 0.0,
        "quantity": float(data["quantity"].sum()),
        "top_product": product_revenue.index[0] if not product_revenue.empty else None,
        "top_region": region_revenue.index[0] if not region_revenue.empty else None,
        "monthly_growth_pct": float(valid_growth.iloc[-1]) if not valid_growth.empty else None,
    }


def grouped_sales(
    data: pd.DataFrame, dimension: str, *, limit: int | None = None
) -> pd.DataFrame:
    """Summarize a sales dimension by revenue, quantity, and unique orders."""
    if data.empty:
        return pd.DataFrame(
            columns=[dimension, "revenue", "quantity", "orders"]
        )
    result = (
        data.groupby(dimension, as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            quantity=("quantity", "sum"),
            orders=("order_id", "nunique"),
        )
        .sort_values("revenue", ascending=False)
    )
    return result.head(limit) if limit is not None else result


def forecast_next_month(data: pd.DataFrame) -> pd.DataFrame | None:
    """Estimate next month's revenue with a trailing three-month mean.

    Forecasts are withheld unless at least six calendar months are available.
    The result is a simple baseline, not a prediction interval.
    """
    monthly = monthly_sales(data)
    if len(monthly) < 6:
        return None
    next_month = monthly["month"].iloc[-1] + pd.offsets.MonthBegin(1)
    estimate = float(monthly["revenue"].tail(3).mean())
    return pd.DataFrame(
        {"month": [next_month], "revenue": [estimate], "kind": ["Estimated"]}
    )
