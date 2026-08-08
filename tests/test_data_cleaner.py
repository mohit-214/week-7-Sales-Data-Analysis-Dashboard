"""Unit tests for the DataCleaner module."""

import sys
import os
import unittest
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sales_analyzer.data_cleaner import DataCleaner


class TestDataCleaner(unittest.TestCase):
    """Test cases for the DataCleaner class."""

    def setUp(self):
        self.sample_data = pd.DataFrame(
            {
                "order_id": ["1", "2", "3", "2", "5"],
                "order_date": [
                    "2024-01-15", "2024-02-10", "2024/03/05",
                    "2024-02-10", "2024-04-20",
                ],
                "customer_id": ["A", None, "C", "B", None],
                "product_name": ["P1", "P2", "P3", "P2", "P5"],
                "category": ["Electronics", "Clothing", "Books",
                             "Clothing", "Sports"],
                "sales_amount": [100.0, 50.0, None, 50.0, 200.0],
                "quantity": [2, 1, 3, 1, None],
            }
        )

    def test_remove_duplicates(self):
        cleaner = DataCleaner(self.sample_data)
        cleaner.remove_duplicates()
        self.assertEqual(len(cleaner.data), 4)

    def test_fix_data_types(self):
        cleaner = DataCleaner(self.sample_data)
        cleaner.fix_data_types()
        self.assertTrue(
            pd.api.types.is_datetime64_any_dtype(cleaner.data["order_date"])
        )
        self.assertTrue(
            pd.api.types.is_numeric_dtype(cleaner.data["sales_amount"])
        )

    def test_handle_missing_values(self):
        cleaner = DataCleaner(self.sample_data)
        cleaner.handle_missing_values()
        self.assertFalse(cleaner.data["sales_amount"].isnull().any())
        self.assertFalse(cleaner.data["customer_id"].isnull().any())

    def test_full_clean(self):
        cleaner = DataCleaner(self.sample_data)
        result = cleaner.clean()
        self.assertFalse(result.isnull().any().any())
        self.assertFalse(result.duplicated().any())


if __name__ == "__main__":
    unittest.main()
