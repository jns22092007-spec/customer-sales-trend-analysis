"""Focused tests for cleaning and analytical calculations."""

import unittest

import pandas as pd

from analysis import (
    build_analysis_export,
    calculate_kpis,
    clean_sales_data,
    forecast_next_month,
    monthly_sales,
    rfm_segments,
)
from modules.data_cleaning import DataValidationError


class DataCleaningTests(unittest.TestCase):
    def test_cleaning_reports_duplicates_invalid_rows_and_revenue_mismatch(self):
        source = pd.DataFrame(
            [
                ["O1", "2025-01-01", "C1", "P1", 2, 5, "North", "Online", 7],
                ["O1", "2025-01-01", "C1", "P1", 2, 5, "North", "Online", 7],
                ["O2", "not-a-date", "C2", "P2", 1, 3, "South", "Retail", 3],
                ["O3", "2025-03-01", "C3", "P3", 1, 4, "West", "Online", 4],
            ],
            columns=[
                "order_id",
                "order_date",
                "customer_id",
                "product",
                "quantity",
                "unit_price",
                "region",
                "sales_channel",
                "revenue",
            ],
        )

        cleaned, report = clean_sales_data(source)

        self.assertEqual(len(cleaned), 2)
        self.assertEqual(report.duplicate_rows, 1)
        self.assertEqual(report.invalid_rows, 1)
        self.assertEqual(report.revenue_values_recalculated, 1)
        self.assertEqual(cleaned.loc[0, "revenue"], 10)
        self.assertEqual(cleaned.loc[0, "customer_name"], "C1")

    def test_missing_required_columns_raise_a_clear_error(self):
        with self.assertRaisesRegex(DataValidationError, "Missing required columns"):
            clean_sales_data(pd.DataFrame({"order_id": ["O1"]}))


class SalesAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.data = pd.DataFrame(
            {
                "order_id": ["O1", "O2", "O3", "O4", "O5", "O6"],
                "order_date": pd.to_datetime(
                    [
                        "2025-01-02",
                        "2025-02-02",
                        "2025-03-02",
                        "2025-04-02",
                        "2025-05-02",
                        "2025-06-02",
                    ]
                ),
                "customer_id": ["C1", "C1", "C2", "C2", "C3", "C3"],
                "customer_name": ["One", "One", "Two", "Two", "Three", "Three"],
                "product": ["A", "A", "B", "B", "C", "C"],
                "quantity": [1, 1, 1, 1, 1, 1],
                "unit_price": [10, 20, 30, 40, 50, 60],
                "region": ["N", "N", "S", "S", "W", "W"],
                "sales_channel": ["Online", "Online", "Retail", "Retail", "Online", "Online"],
                "revenue": [10, 20, 30, 40, 50, 60],
            }
        )

    def test_kpis_and_monthly_growth_use_order_level_and_calendar_values(self):
        kpis = calculate_kpis(self.data)
        monthly = monthly_sales(self.data)

        self.assertEqual(kpis["revenue"], 210)
        self.assertEqual(kpis["orders"], 6)
        self.assertEqual(kpis["average_order_value"], 35)
        self.assertAlmostEqual(monthly.iloc[1]["growth_pct"], 100)
        self.assertEqual(len(monthly), 6)

    def test_forecast_requires_six_months_and_exports_metrics(self):
        self.assertIsNotNone(forecast_next_month(self.data))
        self.assertIsNone(forecast_next_month(self.data.iloc[:5]))
        exported = build_analysis_export(self.data)
        self.assertIn("KPI", set(exported["section"]))
        self.assertIn("Monthly", set(exported["section"]))

    def test_growth_is_unavailable_when_the_previous_month_has_no_revenue(self):
        data = self.data.iloc[:2].copy()
        data.loc[data.index[0], "revenue"] = 0

        monthly = monthly_sales(data)

        self.assertTrue(pd.isna(monthly.iloc[1]["growth_pct"]))

    def test_rfm_requires_three_customers(self):
        self.assertIsNone(rfm_segments(self.data.iloc[:2]))
        segments = rfm_segments(self.data)
        self.assertIsNotNone(segments)
        self.assertTrue(segments["rfm_score"].between(3, 12).all())


if __name__ == "__main__":
    unittest.main()
