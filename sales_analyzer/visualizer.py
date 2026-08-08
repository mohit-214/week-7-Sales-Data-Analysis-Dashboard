"""
visualizer.py - Create visualizations for sales data.
Includes line charts, bar charts, pie charts, and dashboards.
"""

import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates


class Visualizer:
    """Create visualizations from sales analysis results."""

    def __init__(self, output_dir="data/reports/visuals"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _save(self, fig, filename):
        """Save a figure to the output directory."""
        path = os.path.join(self.output_dir, filename)
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print(f"Saved visualization: {path}")
        return path

    def sales_trend_line(self, data, output_name="sales_trend.png"):
        """Create a line chart of sales trends over time."""
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.plot(
            data["month"],
            data["total_sales"],
            marker="o",
            linewidth=2,
            color="#1f77b4",
        )
        ax.set_title("Monthly Sales Trend", fontsize=16, fontweight="bold")
        ax.set_xlabel("Month")
        ax.set_ylabel("Total Sales ($)")
        ax.grid(True, alpha=0.3)
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        return self._save(fig, output_name)

    def category_pie(self, data, output_name="category_pie.png"):
        """Create a pie chart of sales by category."""
        fig, ax = plt.subplots(figsize=(8, 8))
        colors = plt.cm.Set3(np.linspace(0, 1, len(data)))
        ax.pie(
            data["sales_amount"],
            labels=data["category"],
            autopct="%1.1f%%",
            colors=colors,
            startangle=90,
        )
        ax.set_title("Sales Distribution by Category", fontsize=16, fontweight="bold")
        ax.axis("equal")
        fig.tight_layout()
        return self._save(fig, output_name)

    def monthly_sales_bar(self, data, output_name="monthly_sales_bar.png"):
        """Create a bar chart of monthly sales."""
        fig, ax = plt.subplots(figsize=(12, 6))
        bars = ax.bar(
            data["month"],
            data["total_sales"],
            color="#2ca02c",
            edgecolor="black",
        )
        ax.set_title("Monthly Sales Bar Chart", fontsize=16, fontweight="bold")
        ax.set_xlabel("Month")
        ax.set_ylabel("Total Sales ($)")
        ax.grid(True, axis="y", alpha=0.3)
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        return self._save(fig, output_name)

    def top_products_bar(self, data, output_name="top_products_bar.png"):
        """Create a horizontal bar chart of top products."""
        fig, ax = plt.subplots(figsize=(10, 8))
        data = data.sort_values("sales_amount")
        ax.barh(
            data["product_name"],
            data["sales_amount"],
            color="#ff7f0e",
            edgecolor="black",
        )
        ax.set_title("Top Selling Products", fontsize=16, fontweight="bold")
        ax.set_xlabel("Total Sales ($)")
        fig.tight_layout()
        return self._save(fig, output_name)

    def customer_segment_pie(self, customer_stats, output_name="customer_segments.png"):
        """Create a pie chart of customer segments."""
        segments = customer_stats.groupby("segment")["total_spend"].sum()
        fig, ax = plt.subplots(figsize=(8, 8))
        colors = ["#d62728", "#ff7f0e", "#1f77b4"]
        ax.pie(
            segments.values,
            labels=segments.index,
            autopct="%1.1f%%",
            colors=colors,
            startangle=90,
        )
        ax.set_title("Revenue by Customer Segment", fontsize=16, fontweight="bold")
        ax.axis("equal")
        fig.tight_layout()
        return self._save(fig, output_name)

    def forecast_chart(self, forecast_data, output_name="sales_forecast.png"):
        """Create a line chart showing historical and forecasted sales."""
        fig, ax = plt.subplots(figsize=(12, 6))
        hist = forecast_data[~forecast_data["forecast"]]
        fut = forecast_data[forecast_data["forecast"]]

        ax.plot(
            hist["month"],
            hist["total_sales"],
            marker="o",
            label="Historical Sales",
            color="#1f77b4",
            linewidth=2,
        )
        if not fut.empty:
            ax.plot(
                fut["month"],
                fut["total_sales"],
                marker="o",
                linestyle="--",
                label="Forecast (Moving Average)",
                color="#d62728",
                linewidth=2,
            )
        ax.set_title("Sales Forecast (Moving Average)", fontsize=16, fontweight="bold")
        ax.set_xlabel("Month")
        ax.set_ylabel("Total Sales ($)")
        ax.legend()
        ax.grid(True, alpha=0.3)
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        return self._save(fig, output_name)

    def create_dashboard(self, monthly, category, top_products, output_name="dashboard.png"):
        """
        Create a dashboard with multiple charts in a single figure.
        """
        fig = plt.figure(figsize=(16, 12))
        fig.suptitle("Sales Data Analysis Dashboard", fontsize=20, fontweight="bold")

        # Monthly sales
        ax1 = fig.add_subplot(2, 2, 1)
        ax1.plot(monthly["month"], monthly["total_sales"], marker="o", color="#1f77b4")
        ax1.set_title("Monthly Sales Trend")
        ax1.tick_params(axis="x", rotation=45)
        ax1.grid(True, alpha=0.3)

        # Category pie
        ax2 = fig.add_subplot(2, 2, 2)
        ax2.pie(
            category["sales_amount"],
            labels=category["category"],
            autopct="%1.0f%%",
        )
        ax2.set_title("Sales by Category")

        # Top products
        ax3 = fig.add_subplot(2, 2, 3)
        tp = top_products.sort_values("sales_amount").tail(8)
        ax3.barh(tp["product_name"], tp["sales_amount"], color="#2ca02c")
        ax3.set_title("Top Products")
        ax3.set_xlabel("Sales ($)")

        # Monthly bar
        ax4 = fig.add_subplot(2, 2, 4)
        ax4.bar(monthly["month"], monthly["total_sales"], color="#ff7f0e")
        ax4.set_title("Monthly Sales Bar")
        ax4.tick_params(axis="x", rotation=45)

        fig.tight_layout(rect=[0, 0, 1, 0.95])
        return self._save(fig, output_name)
