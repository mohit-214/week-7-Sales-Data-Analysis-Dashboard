"""
reporter.py - Generate reports and export analysis results.
Creates summary statistics, executive reports, and exports to multiple formats.
"""

import os
import pandas as pd
import numpy as np
from datetime import datetime


class Reporter:
    """Generate and export analysis reports."""

    def __init__(self, analyzer, output_dir="data/reports"):
        self.analyzers = None
        self.analyzer = analyzer
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def _save(self, filename):
        return os.path.join(self.output_dir, filename)

    def generate_summary_stats(self):
        """Generate summary statistics from analysis results."""
        stats = self.analyzer.basic_statistics()
        summary = pd.DataFrame(
            {
                "Metric": [
                    "Total Sales",
                    "Total Orders",
                    "Average Order Value",
                    "Unique Customers",
                    "Unique Products",
                    "Total Quantity",
                    "Minimum Sale",
                    "Maximum Sale",
                    "Std Dev of Sales",
                ],
                "Value": [
                    f"${stats['total_sales']:,.2f}",
                    stats["total_orders"],
                    f"${stats['average_order_value']:,.2f}",
                    stats["unique_customers"],
                    stats["unique_products"],
                    stats["total_quantity"],
                    f"${stats['min_sale']:,.2f}",
                    f"${stats['max_sale']:,.2f}",
                    f"${stats['std_sale']:,.2f}",
                ],
            }
        )
        return summary

    def generate_executive_report(self):
        """Generate an executive summary report with key insights."""
        stats = self.analyzer.basic_statistics()
        categories = self.analyzer.sales_by_category()
        monthly = self.analyzer.monthly_trends()
        growth = self.analyzer.monthly_growth_rates()
        patterns = self.analyzer.customer_purchase_patterns()
        conc = self.analyzer.top_customer_concentration()
        recommendations = self.analyzer.recommendations()

        # Report strings
        period_min = monthly["month"].iloc[0]
        period_max = monthly["month"].iloc[-1]

        lines = []
        lines.append("=" * 60)
        lines.append("📊 SALES DATA ANALYSIS REPORT")
        lines.append("=" * 60)
        lines.append(f"\n📅 Analysis Period: {period_min} - {period_max}")
        lines.append(f"\n📈 BASIC STATISTICS:")
        lines.append(f"- Total Sales: ${stats['total_sales']:,}M"
                     if stats['total_sales'] > 1e6 else
                     f"- Total Sales: ${stats['total_sales']:,.2f}")
        lines.append(f"- Total Orders: {stats['total_orders']:,}")
        lines.append(f"- Average Order Value: ${stats['average_order_value']:,.2f}")
        lines.append(f"- Unique Customers: {stats['unique_customers']:,}")
        lines.append(f"- Unique Products: {stats['unique_products']:,}")

        lines.append(f"\n🏆 TOP PRODUCT CATEGORIES:")
        for i, row in categories.iterrows():
            lines.append(
                f"{i+1}. {row['category']}: ${row['sales_amount']:,.2f} "
                f"({row['percentage']:.1f}%)"
            )

        lines.append(f"\n📅 MONTHLY TRENDS:")
        highest = monthly.loc[monthly["total_sales"].idxmax()]
        lowest = monthly.loc[monthly["total_sales"].idxmin()]
        lines.append(f"- Highest Sales Month: {highest['month']} "
                     f"(${highest['total_sales']:,.0f})")
        lines.append(f"- Lowest Sales Month: {lowest['month']} "
                     f"(${lowest['total_sales']:,.0f})")
        lines.append(f"- Average Monthly Sales: "
                     f"${monthly['total_sales'].mean():,.2f}")

        # Find best growth month
        growth_valid = growth.dropna()
        if not growth_valid.empty:
            best = growth_valid.loc[growth_valid["growth_rate"].idxmax()]
            lines.append(f"- Best Growth Month: {best['month']} "
                         f"(+{best['growth_rate']:.1f}%)")

        lines.append(f"\n👥 CUSTOMER INSIGHTS:")
        lines.append(f"- Repeat Customers: {patterns['repeat_customers']:,} "
                     f"({patterns['repeat_rate']:.1f}%)")
        lines.append(f"- Average Customer Value: "
                     f"${patterns['avg_customer_value']:,.2f}")
        lines.append(f"- Top {conc['top_customers']}% Customers Generate: "
                     f"{conc['top_revenue_share']:.1f}% of revenue")

        lines.append(f"\n💰 RECOMMENDATIONS:")
        for i, rec in enumerate(recommendations, 1):
            lines.append(f"{i}. {rec}")

        lines.append("\n" + "=" * 60)
        return "\n".join(lines)

    def export_to_excel(self, filename="analysis_results.xlsx"):
        """Export all analysis results to a single Excel file."""
        path = self._save(filename)
        path = os.path.abspath(path)
        with pd.ExcelWriter(path, engine="openpyxl") as writer:
            self.generate_summary_stats().to_excel(
                writer, sheet_name="Summary", index=False
            )
            self.analyzer.top_products(20).to_excel(
                writer, sheet_name="Top_Products", index=False
            )
            self.analyzer.sales_by_category().to_excel(
                writer, sheet_name="Category_Sales", index=False
            )
            self.analyzer.monthly_trends().to_excel(
                writer, sheet_name="Monthly_Trends", index=False
            )
            self.analyzer.monthly_growth_rates().to_excel(
                writer, sheet_name="Monthly_Growth", index=False
            )
            patterns = self.analyzer.customer_purchase_patterns()
            patterns["customer_stats"].to_excel(
                writer, sheet_name="Customer_Stats", index=False
            )
            self.analyzer.moving_average_forecast().to_excel(
                writer, sheet_name="Forecast", index=False
            )
        print(f"Exported analysis results to: {path}")
        return path

    def export_csv(self, filename_prefix="analysis"):
        """Export key analysis results to CSV files."""
        exports = {
            "top_products": self.analyzer.top_products(20),
            "category_sales": self.analyzer.sales_by_category(),
            "monthly_trends": self.analyzer.monthly_trends(),
            "monthly_growth": self.analyzer.monthly_growth_rates(),
            "forecast": self.analyzer.moving_average_forecast(),
        }
        paths = []
        for name, df in exports.items():
            path = os.path.abspath(self._save(f"{filename_prefix}_{name}.csv"))
            df.to_csv(path, index=False)
            paths.append(path)
            print(f"Exported: {path}")
        return paths

    def save_cleaned_data(self, cleaned_df, path="data/processed/sales_data_clean.csv"):
        """Save the cleaned dataset."""
        path = os.path.abspath(path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        cleaned_df.to_csv(path, index=False)
        print(f"Saved cleaned dataset to: {path}")
        return path

    def create_html_report(self, filename="report.html"):
        """Create an interactive HTML report."""
        stats = self.analyzer.basic_statistics()
        categories = self.analyzer.sales_by_category()
        monthly = self.analyzer.monthly_trends()
        path = self._save(filename)

        # Build category table HTML
        cat_rows = "".join(
            f"<tr><td>{i+1}</td><td>{r['category']}</td>"
            f"<td>${r['sales_amount']:,.2f}</td>"
            f"<td>{r['percentage']:.1f}%</td></tr>"
            for i, r in categories.iterrows()
        )

        # Monthly table
        mon_rows = "".join(
            f"<tr><td>{r['month']}</td><td>${r['total_sales']:,.2f}</td></tr>"
            for r in monthly.itertuples()
        )

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sales Data Analysis Report</title>
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
  .container {{ max-width: 900px; margin: auto; background: white;
                padding: 30px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,.1); }}
  h1 {{ color: #1f77b4; text-align: center; }}
  h2 {{ color: #333; border-bottom: 2px solid #1f77b4; padding-bottom: 5px; }}
  .stat-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; }}
  .stat {{ background: #eef4fb; padding: 15px; border-radius: 6px; text-align: center; }}
  .stat .value {{ font-size: 22px; font-weight: bold; color: #1f77b4; }}
  .stat .label {{ font-size: 13px; color: #666; }}
  table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
  th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
  th {{ background-color: #f2f2f2; }}
  img {{ max-width: 100%; border-radius: 6px; margin: 10px 0; }}
  .rec {{ background: #fff8e1; border-left: 4px solid #ffb300; padding: 12px; margin: 8px 0; }}
  footer {{ text-align: center; color: #999; margin-top: 30px; }}
</style>
</head>
<body>
<div class="container">
<h1>📊 Sales Data Analysis Report</h1>
<p style="text-align:center;color:#666;">
  Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}</p>

<h2>Key Statistics</h2>
<div class="stat-grid">
  <div class="stat"><div class="value">${stats['total_sales']:,.0f}</div>
    <div class="label">Total Sales</div></div>
  <div class="stat"><div class="value">{stats['total_orders']:,}</div>
    <div class="label">Total Orders</div></div>
  <div class="stat"><div class="value">${stats['average_order_value']:,.0f}</div>
    <div class="label">Avg Order Value</div></div>
  <div class="stat"><div class="value">{stats['unique_customers']:,}</div>
    <div class="label">Unique Customers</div></div>
  <div class="stat"><div class="value">{stats['unique_products']:,}</div>
    <div class="label">Unique Products</div></div>
  <div class="stat"><div class="value">${stats['max_sale']:,.0f}</div>
    <div class="label">Max Sale</div></div>
</div>

<h2>Sales by Category</h2>
<table>
<tr><th>Rank</th><th>Category</th><th>Sales</th><th>Share</th></tr>
{cat_rows}
</table>

<h2>Monthly Sales</h2>
<table>
<tr><th>Month</th><th>Sales</th></tr>
{mon_rows}
</table>

<h2>Visualizations</h2>
<img src="visuals/sales_trend.png" alt="Sales Trend">
<img src="visuals/category_pie.png" alt="Category Pie">
<img src="visuals/monthly_sales_bar.png" alt="Monthly Sales">

<footer>Sales Data Analysis Dashboard &copy; 2024</footer>
</div>
</body>
</html>
"""
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"Created HTML report: {os.path.abspath(path)}")
        return os.path.abspath(path)
