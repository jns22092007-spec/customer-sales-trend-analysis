"""Public analysis helpers for the Customer Sales Trend Analysis project."""

import pandas as pd

from modules.customer_analysis import customer_summary, rfm_segments
from modules.data_cleaning import (
    CleaningReport,
    DataValidationError,
    clean_sales_data,
)
from modules.sales_analysis import (
    calculate_kpis,
    forecast_next_month,
    grouped_sales,
    monthly_sales,
)


def build_analysis_export(data: pd.DataFrame) -> pd.DataFrame:
    """Create a flat CSV-friendly export of the selected analysis results."""
    kpis = calculate_kpis(data)
    rows = [
        {"section": "KPI", "metric": name, "value": value, "period": ""}
        for name, value in kpis.items()
    ]
    monthly = monthly_sales(data)
    for record in monthly.to_dict(orient="records"):
        rows.append(
            {
                "section": "Monthly",
                "metric": "revenue",
                "value": record["revenue"],
                "period": record["month"].strftime("%Y-%m"),
            }
        )
        rows.append(
            {
                "section": "Monthly",
                "metric": "growth_pct",
                "value": record["growth_pct"],
                "period": record["month"].strftime("%Y-%m"),
            }
        )
    for dimension in ("product", "region", "sales_channel"):
        for record in grouped_sales(data, dimension).to_dict(orient="records"):
            rows.append(
                {
                    "section": dimension,
                    "metric": str(record[dimension]),
                    "value": record["revenue"],
                    "period": "",
                }
            )
    return pd.DataFrame(rows, columns=["section", "metric", "value", "period"])


__all__ = [
    "CleaningReport",
    "DataValidationError",
    "build_analysis_export",
    "calculate_kpis",
    "clean_sales_data",
    "customer_summary",
    "forecast_next_month",
    "grouped_sales",
    "monthly_sales",
    "rfm_segments",
]
