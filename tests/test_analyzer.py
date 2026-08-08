"""Unit tests for the SalesAnalyzer module."""

import sys
import os
import unittest
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sales_analyzer.analyzer import SalesAnalyzer


class TestSalesAnalyzer(unittest.TestCase):
    """Test cases for the SalesAnalyzer class."""

    def setUp(self):
        dates = pd.date_range("2024-01-01", periods=60, freq="D")
        np.random.seed(42)
        self.data = pd.DataFrame(
            {
                "order_date": dates,
                "customer_id": [f"C{i % 10}" for i in range(60)],
                "product_name": [f"P{i % 5}" for i in range(60)],
                "category": np.random.choice(
                    ["Electronics", "Clothing", "Books"], 60
                ),
                "sales_amount": np.random.uniform(10, 500, 60),
                "quantity": np.random.randint(1, 5, 60),
            }
        )

    def test_basic_statistics(self):
        analyzer = SalesAnalyzer(self.data)
        stats = analyzer.basic_statistics()
        self.assertEqual(stats["total_orders"], 60)
        self.assertAlmostEqual(
            stats["total_sales"], self.data["sales_amount"].sum()
        )
        self.assertEqual(stats["unique_customers"], 10)

    def test_sales_by_category(self):
        analyzer = SalesAnalyzer(self.data)
        result = analyzer.sales_by_category()
        self.assertAlmostEqual(
            result["sales_amount"].sum(), self.data["sales_amount"].sum()
        )
        # Categories should be sorted descending
        self.assertTrue(
            result["sales_amount"].is_monotonic_decreasing
        )

    def test_monthly_trends(self):
        analyzer = SalesAnalyzer(self.data)
        result = analyzer.monthly_trends()
        self.assertGreaterEqual(len(result), 1)
        self.assertIn("total_sales", result.columns)

    def test_monthly_growth_rates(self):
        analyzer = SalesAnalyzer(self.data)
        result = analyzer.monthly_growth_rates()
        self.assertIn("growth_rate", result.columns)

    def test_moving_average_forecast(self):
        analyzer = SalesAnalyzer(self.data)
        result = analyzer.moving_average_forecast()
        self.assertIn("forecast", result.columns)
        self.assertTrue(
            result["forecast"].sum() > 0
        )

    def test_top_customer_concentration(self):
        analyzer = SalesAnalyzer(self.data)
        result = analyzer.top_customer_concentration()
        self.assertGreater(result["top_revenue_share"], 0)
        self.assertLessEqual(result["top_revenue_share"], 100)


if __name__ == "__main__":
    unittest.main()
