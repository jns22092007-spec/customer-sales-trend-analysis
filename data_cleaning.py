"""CSV validation and transparent cleaning for sales records."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = {
    "order_id",
    "order_date",
    "customer_id",
    "product",
    "quantity",
    "unit_price",
    "region",
    "sales_channel",
}


@dataclass(frozen=True)
class CleaningReport:
    """Counts describing every row-level cleaning operation."""

    source_rows: int
    duplicate_rows: int
    invalid_rows: int
    accepted_rows: int
    revenue_values_recalculated: int


class DataValidationError(ValueError):
    """Raised when a dataset cannot be interpreted as sales records."""


def clean_sales_data(source: pd.DataFrame) -> tuple[pd.DataFrame, CleaningReport]:
    """Normalize and validate input columns without hiding discarded rows.

    Exact duplicate rows are kept only once. Rows missing required values or
    with invalid dates, quantities, or prices are excluded and counted.
    Revenue is always calculated from quantity and unit price; supplied
    revenue values are checked and discrepancies are reported.
    """
    if source.empty:
        raise DataValidationError("The uploaded CSV has no data rows.")

    data = source.copy()
    data.columns = [
        str(column).strip().lower().replace(" ", "_") for column in data.columns
    ]
    if len(set(data.columns)) != len(data.columns):
        raise DataValidationError("Column names must be unique after normalization.")

    missing = sorted(REQUIRED_COLUMNS.difference(data.columns))
    if missing:
        raise DataValidationError(
            "Missing required columns: " + ", ".join(missing)
        )

    source_rows = len(data)
    duplicate_mask = data.duplicated(keep="first")
    duplicate_rows = int(duplicate_mask.sum())
    data = data.loc[~duplicate_mask].copy()

    for column in ("order_id", "customer_id", "product", "region", "sales_channel"):
        data[column] = data[column].astype("string").str.strip()

    data["order_date"] = pd.to_datetime(data["order_date"], errors="coerce")
    data["quantity"] = pd.to_numeric(data["quantity"], errors="coerce")
    data["unit_price"] = pd.to_numeric(data["unit_price"], errors="coerce")
    required_text = ("order_id", "customer_id", "product", "region", "sales_channel")
    valid = data[list(required_text)].notna().all(axis=1)
    for column in required_text:
        valid &= data[column].ne("")
    valid &= data["order_date"].notna()
    valid &= data["quantity"].notna() & np.isfinite(data["quantity"])
    valid &= data["quantity"].gt(0)
    valid &= data["unit_price"].notna() & np.isfinite(data["unit_price"])
    valid &= data["unit_price"].ge(0)

    invalid_rows = int((~valid).sum())
    data = data.loc[valid].copy()
    if data.empty:
        raise DataValidationError(
            "No valid sales rows remain. Check the required columns and values."
        )

    if "customer_name" not in data.columns:
        data["customer_name"] = data["customer_id"]
    else:
        data["customer_name"] = (
            data["customer_name"].astype("string").str.strip()
        )
        missing_names = data["customer_name"].isna() | data["customer_name"].eq("")
        data.loc[missing_names, "customer_name"] = data.loc[
            missing_names, "customer_id"
        ]

    calculated_revenue = data["quantity"] * data["unit_price"]
    recalculated_rows = len(data)
    if "revenue" in data.columns:
        supplied_revenue = pd.to_numeric(data["revenue"], errors="coerce")
        agrees = np.isclose(
            supplied_revenue.to_numpy(dtype=float, na_value=np.nan),
            calculated_revenue.to_numpy(dtype=float),
            rtol=1e-6,
            atol=0.01,
            equal_nan=False,
        )
        recalculated_rows = int((~agrees).sum())

    data["revenue"] = calculated_revenue.astype(float)
    data["quantity"] = data["quantity"].astype(float)
    data["unit_price"] = data["unit_price"].astype(float)
    data = data.sort_values("order_date").reset_index(drop=True)

    report = CleaningReport(
        source_rows=source_rows,
        duplicate_rows=duplicate_rows,
        invalid_rows=invalid_rows,
        accepted_rows=len(data),
        revenue_values_recalculated=recalculated_rows,
    )
    return data, report
