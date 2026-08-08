"""
data_loader.py - Load sales data from CSV/Excel files and perform
initial exploration of the dataset.
"""

import os
import pandas as pd


class DataLoader:
    """Load and explore sales data from various file formats."""

    def __init__(self, filepath=None):
        self.filepath = filepath
        self.data = None
        self.source = None

    def load(self, filepath=None):
        """
        Load sales data from CSV or Excel file.

        Parameters
        ----------
        filepath : str, optional
            Path to the data file. Uses the filepath set at init if None.

        Returns
        -------
        pandas.DataFrame
            The loaded sales data.
        """
        if filepath is not None:
            self.filepath = filepath

        if not self.filepath:
            raise ValueError("No filepath provided for loading data.")

        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"Data file not found: {self.filepath}")

        ext = os.path.splitext(self.filepath)[1].lower()

        if ext == ".csv":
            self.data = pd.read_csv(self.filepath)
            self.source = "CSV"
        elif ext in (".xlsx", ".xls"):
            self.data = pd.read_excel(self.filepath)
            self.source = "Excel"
        else:
            raise ValueError(
                f"Unsupported file format: {ext}. "
                "Please provide a CSV or Excel file."
            )

        print(f"Loaded data from {self.source} file: {self.filepath}")
        print(f"Shape: {self.data.shape[0]} rows x {self.data.shape[1]} columns")
        return self.data

    def display_info(self):
        """Display basic information about the dataset."""
        if self.data is None:
            raise ValueError("No data loaded. Call load() first.")

        print("\n" + "=" * 60)
        print("DATASET INFORMATION")
        print("=" * 60)
        print("\n--- Data Types ---")
        print(self.data.dtypes.to_string())

        print("\n--- Basic Info ---")
        buffer = []
        self.data.info(buf=buffer)
        print("".join(buffer))

        print("\n--- First 5 Rows ---")
        print(self.data.head(5).to_string())

        print("\n--- Last 5 Rows ---")
        print(self.data.tail(5).to_string())

    def check_missing_values(self):
        """Check for missing values in the dataset."""
        if self.data is None:
            raise ValueError("No data loaded. Call load() first.")

        missing = self.data.isnull().sum()
        missing = missing[missing > 0]

        print("\n--- Missing Values ---")
        if missing.empty:
            print("No missing values found in the dataset.")
        else:
            print(missing.to_string())
            print(f"\nTotal missing values: {self.data.isnull().sum().sum():,}")

        return missing

    def preview(self, n=5):
        """Return a preview of the first n rows."""
        if self.data is None:
            raise ValueError("No data loaded. Call load() first.")
        return self.data.head(n)
