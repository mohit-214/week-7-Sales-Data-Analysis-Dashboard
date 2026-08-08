"""
Sales Data Analysis Dashboard package.

A comprehensive sales data analysis system that loads sales data,
performs various analyses, generates insights, and creates visual reports.
"""

__version__ = "1.0.0"
__author__ = "Sales Analysis Team"

from .data_loader import DataLoader
from .data_cleaner import DataCleaner
from .analyzer import SalesAnalyzer
from .visualizer import Visualizer
from .reporter import Reporter

__all__ = [
    "DataLoader",
    "DataCleaner",
    "SalesAnalyzer",
    "Visualizer",
    "Reporter",
]
