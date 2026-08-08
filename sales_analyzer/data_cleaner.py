"""
data_cleaner.py - Clean and preprocess sales data.
Handles missing values, duplicate records, and data type issues.
"""

import pandas as pd
import numpy as np


class DataCleaner:
    """Clean and preprocess sales data."""

    def __init__(self, data=None):
        self.data = data
        self.cleaning_log = []

    def set_data(self, data):
        """Set the data to be cleaned."""
        self.data = data.copy()
        return self

    def _log(self, message):
        self.cleaning_log.append(message)
        print(message)

    def clean(self, data=None):
        """
        Run the full cleaning pipeline.

        Parameters
        ----------
        data : pandas.DataFrame, optional
            Data to clean. Uses existing data if None.

        Returns
        -------
        pandas.DataFrame
            The cleaned dataset.
        """
        if data is not None:
            self.data = data.copy()
        if self.data is None:
            raise ValueError("No data available for cleaning.")

        self.cleaning_log = []
        print("\n" + "=" * 60)
        print("DATA CLEANING PIPELINE")
        print("=" * 60)

        self.handle_missing_values()
        self.remove_duplicates()
        self.fix_data_types()
        self.validate_clean_data()

        return self.data

    def handle_missing_values(self):
        """Handle missing values in the dataset."""
        before = self.data.isnull().sum().sum()

        # Drop rows with all missing values
        self.data.dropna(how="all", inplace=True)

        if "sales_amount" in self.data.columns:
            # Fill missing sales_amount with column median
            median_sales = self.data["sales_amount"].median()
            self.data["sales_amount"].fillna(median_sales, inplace=True)
            self._log(f"Filled missing sales_amount with median: ${median_sales:,.2f}")

        if "quantity" in self.data.columns:
            self.data["quantity"].fillna(0, inplace=True)
            self._log("Filled missing quantity with 0")

        if "customer_id" in self.data.columns:
            self.data["customer_id"].fillna("UNKNOWN", inplace=True)
            self._log("Filled missing customer_id with 'UNKNOWN'")

        # For categorical columns, fill with 'Unknown'
        categorical_cols = ["category", "product_name", "region", "city"]
        for col in categorical_cols:
            if col in self.data.columns:
                self.data[col].fillna("Unknown", inplace=True)

        after = self.data.isnull().sum().sum()
        self._log(f"Missing values handled: {before} -> {after} remaining")

    def remove_duplicates(self):
        """Remove duplicate records from the dataset."""
        before = len(self.data)
        self.data.drop_duplicates(inplace=True)
        after = len(self.data)
        removed = before - after
        self._log(f"Removed {removed} duplicate rows ({before} -> {after})")

    def fix_data_types(self):
        """Fix data type issues in the dataset."""
        # Convert date column to datetime
        date_cols = ["order_date", "date", "purchase_date"]
        for col in date_cols:
            if col in self.data.columns:
                self.data[col] = pd.to_datetime(self.data[col], errors="coerce")
                self._log(f"Converted '{col}' to datetime")

        # Convert numeric columns
        numeric_cols = ["sales_amount", "quantity", "price", "unit_price"]
        for col in numeric_cols:
            if col in self.data.columns:
                self.data[col] = pd.to_numeric(
                    self.data[col], errors="coerce"
                )
                self._log(f"Converted '{col}' to numeric")

        # Convert category to categorical
        if "category" in self.data.columns:
            self.data["category"] = self.data["category"].astype("category")
            self._log("Converted 'category' to categorical type")

        # Convert customer_id to string
        if "customer_id" in self.data.columns:
            self.data["customer_id"] = self.data["customer_id"].astype(str)
            self._log("Converted 'customer_id' to string type")

    def validate_clean_data(self):
        """Validate the cleaned dataset."""
        self.data = self.data[self.data["sales_amount"] > 0] if "sales_amount" in self.data.columns else self.data
        self._log(f"Final cleaned dataset shape: {self.data.shape}")
