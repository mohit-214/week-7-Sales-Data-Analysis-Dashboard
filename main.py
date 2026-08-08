"""
main.py - Command-line interface for the Sales Data Analysis Dashboard.

Provides an interactive menu for running different sales analyses.
"""

import os
import sys
import argparse
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Add project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sales_analyzer import (
    DataLoader,
    DataCleaner,
    SalesAnalyzer,
    Visualizer,
    Reporter,
)

DEFAULT_DATA_PATH = "data/raw/sales_data.csv"
CLEAN_DATA_PATH = "data/processed/sales_data_clean.csv"


def generate_sample_data(path=DEFAULT_DATA_PATH, n_orders=4567):
    """
    Generate a realistic sample sales dataset.

    Parameters
    ----------
    path : str
        Output path for the CSV file.
    n_orders : int
        Number of orders to generate.
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)

    np.random.seed(42)

    products = {
        "Electronics": [
            ("Smartphone X", 699.99), ("Laptop Pro 15", 1299.99),
            ("Wireless Earbuds", 149.99), ("4K Smart TV", 899.99),
            ("Smart Watch", 249.99), ("Bluetooth Speaker", 79.99),
            ("Tablet 10", 399.99), ("Digital Camera", 549.99),
            ("Gaming Console", 499.99), ("Mechanical Keyboard", 129.99),
        ],
        "Clothing": [
            ("Classic Denim Jacket", 89.99), ("Cotton T-Shirt", 19.99),
            ("Running Shoes", 119.99), ("Winter Coat", 179.99),
            ("Casual Chinos", 59.99), ("Formal Shirt", 49.99),
            ("Leather Belt", 39.99), ("Wool Scarf", 29.99),
            ("Sports Shorts", 34.99), ("Designer Dress", 149.99),
        ],
        "Home & Garden": [
            ("Coffee Maker", 89.99), ("Air Purifier", 199.99),
            ("Garden Tool Set", 79.99), ("Memory Foam Pillow", 39.99),
            ("Standing Desk", 399.99), ("Robot Vacuum", 299.99),
            ("Indoor Plant Set", 49.99), ("Cordless Drill", 129.99),
            ("LED Floor Lamp", 69.99), ("Espresso Machine", 499.99),
        ],
        "Books": [
            ("Bestselling Novel", 24.99), ("Data Science Handbook", 59.99),
            ("Cookbook Collection", 34.99), ("Children's Storybook", 14.99),
            ("History Textbook", 45.99), ("Self-Help Guide", 21.99),
            ("Sci-Fi Trilogy", 29.99), ("Biography Set", 27.99),
            ("Poetry Anthology", 19.99), ("Mystery Series", 32.99),
        ],
        "Sports": [
            ("Yoga Mat", 29.99), ("Adjustable Dumbbells", 179.99),
            ("Mountain Bike", 799.99), ("Tennis Racket", 129.99),
            ("Football", 49.99), ("Treadmill", 999.99),
            ("Swimming Goggles", 19.99), ("Weight Bench", 249.99),
            ("Hiking Backpack", 89.99), ("Basketball", 39.99),
        ],
    }

    regions = ["North", "South", "East", "West"]
    cities = {
        "North": ["New York", "Chicago", "Boston", "Detroit"],
        "South": ["Dallas", "Houston", "Miami", "Atlanta"],
        "East": ["Washington", "Philadelphia", "Boston", "New Jersey"],
        "West": ["Los Angeles", "San Francisco", "Seattle", "Denver"],
    }

    # Seasonal boost factors (Q4 higher, Feb lower)
    monthly_factor = {
        1: 0.95, 2: 0.75, 3: 0.9, 4: 0.85, 5: 1.0,
        6: 1.05, 7: 1.0, 8: 0.95, 9: 1.1, 10: 1.15,
        11: 1.4, 12: 1.3,
    }

    records = []
    start = datetime(2024, 1, 1)
    end = datetime(2024, 12, 31)
    total_days = (end - start).days + 1

    for i in range(n_orders):
        # Random date in 2024, weighted toward high-sales months
        day_offset = np.random.randint(0, total_days)
        date = start + timedelta(days=day_offset)
        month_factor = monthly_factor[date.month]

        if np.random.rand() > 0.55:
            # Boosted weight - pick a date in a high month
            high_month = np.random.choice([9, 10, 11, 12])
            day_offset = np.random.randint(0, 28)
            date = datetime(2024, high_month, 1) + timedelta(days=day_offset)

        category = np.random.choice(list(products.keys()),
                                    p=[0.35, 0.25, 0.20, 0.12, 0.08])
        product, unit_price = products[category][
            np.random.randint(0, len(products[category]))
        ]
        quantity = np.random.randint(1, 6)
        price_override = unit_price * np.random.uniform(0.9, 1.2)
        sales_amount = quantity * price_override * month_factor

        region = np.random.choice(regions)
        city = np.random.choice(cities[region])
        customer_id = f"CUST-{np.random.randint(1000, 2500):04d}"

        records.append(
            {
                "order_id": f"ORD-{i+1:05d}",
                "order_date": date.strftime("%Y-%m-%d"),
                "customer_id": customer_id,
                "product_name": product,
                "category": category,
                "region": region,
                "city": city,
                "quantity": quantity,
                "unit_price": round(unit_price, 2),
                "sales_amount": round(sales_amount, 2),
            }
        )

    df = pd.DataFrame(records)

    # Introduce some missing values and duplicates for cleaning demo
    # 3% missing sales_amount
    nan_indices = np.random.choice(df.index, size=int(len(df) * 0.03), replace=False)
    df.loc[nan_indices, "sales_amount"] = np.nan

    # 2% missing quantity
    nan_qty = np.random.choice(df.index, size=int(len(df) * 0.02), replace=False)
    df.loc[nan_qty, "quantity"] = np.nan

    # 1% missing city
    nan_city = np.random.choice(df.index, size=int(len(df) * 0.01), replace=False)
    df.loc[nan_city, "city"] = np.nan

    # Add ~1% duplicates
    dup_indices = np.random.choice(df.index, size=int(len(df) * 0.01), replace=False)
    dups = df.iloc[dup_indices]
    df = pd.concat([df, dups], ignore_index=True)

    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Generated sample dataset with {len(df):,} records -> {path}")
    return df


def run_full_pipeline(data_path=DEFAULT_DATA_PATH):
    """Run the complete analysis pipeline with visualizations and reports."""
    # 1. Load
    print("\n" + "=" * 60)
    print("STEP 1: LOADING DATA")
    loader = DataLoader(data_path)
    raw_data = loader.load()
    loader.display_info()
    loader.check_missing_values()

    # 2. Clean
    cleaner = DataCleaner()
    clean_data = cleaner.clean(raw_data)
    reporter_temp = Reporter(SalesAnalyzer(clean_data))
    reporter_temp.save_cleaned_data(clean_data, CLEAN_DATA_PATH)

    # 3. Analyze
    analyzer = SalesAnalyzer(clean_data)
    visualizer = Visualizer()
    reporter = Reporter(analyzer)

    # 4. Visualizations
    print("\n" + "=" * 60)
    print("STEP 3: GENERATING VISUALIZATIONS")
    monthly = analyzer.monthly_trends()
    category = analyzer.sales_by_category()
    top_products = analyzer.top_products(10)
    forecast = analyzer.moving_average_forecast()

    visualizer.sales_trend_line(monthly)
    visualizer.category_pie(category)
    visualizer.monthly_sales_bar(monthly)
    visualizer.top_products_bar(top_products)
    patterns = analyzer.customer_purchase_patterns()
    visualizer.customer_segment_pie(patterns["customer_stats"])
    visualizer.forecast_chart(forecast)
    visualizer.create_dashboard(monthly, category, top_products)

    # 5. Report
    print("\n" + "=" * 60)
    print("STEP 4: GENERATING REPORTS")
    executive = reporter.generate_executive_report()
    print(executive)

    # Save the executive report
    report_path = os.path.join(reporter.output_dir, "executive_report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(executive)
    print(f"\nExecutive report saved to: {os.path.abspath(report_path)}")

    reporter.export_to_excel()
    reporter.export_csv()
    reporter.create_html_report()

    print("\n" + "=" * 60)
    print("✅ FULL ANALYSIS COMPLETE!")
    print(f"All reports saved in: {os.path.abspath(reporter.output_dir)}")
    print("=" * 60)


def run_interactive_menu(data_path=DEFAULT_DATA_PATH):
    """Run an interactive CLI menu for different analyses."""
    loader = DataLoader(data_path)
    raw_data = loader.load()
    cleaner = DataCleaner()
    clean_data = cleaner.clean(raw_data)
    analyzer = SalesAnalyzer(clean_data)

    while True:
        print("\n" + "=" * 60)
        print("📊 SALES DATA ANALYSIS DASHBOARD")
        print("=" * 60)
        print("1. Basic Statistics")
        print("2. Sales by Category")
        print("3. Top Products")
        print("4. Monthly Sales Trends")
        print("5. Monthly Growth Rates")
        print("6. Customer Insights")
        print("7. Sales Forecast (Moving Average)")
        print("8. Recommendations")
        print("9. Generate Visualizations")
        print("10. Export Reports (Excel/CSV)")
        print("11. Full Pipeline (All + HTML Report)")
        print("0. Exit")
        print("=" * 60)

        choice = input("Enter your choice: ").strip()

        if choice == "0":
            print("Exiting. Goodbye!")
            break
        elif choice == "1":
            stats = analyzer.basic_statistics()
            print("\n📈 BASIC STATISTICS:")
            for k, v in stats.items():
                if isinstance(v, float):
                    print(f"  - {k.replace('_', ' ').title()}: ${v:,.2f}")
                else:
                    print(f"  - {k.replace('_', ' ').title()}: {v:,}")
        elif choice == "2":
            print("\n🏆 SALES BY CATEGORY:")
            cat = analyzer.sales_by_category()
            total = cat["sales_amount"].sum()
            for _, row in cat.iterrows():
                pct = row["sales_amount"] / total * 100
                bar = "#" * int(pct / 2)
                print(f"  {row['category']:<15} ${row['sales_amount']:>12,.2f} "
                      f"({pct:5.1f}%) {bar}")
        elif choice == "3":
            print("\n🏆 TOP PRODUCTS:")
            for i, row in analyzer.top_products(15).iterrows():
                print(f"  {i+1:2d}. {row['product_name']:<28} "
                      f"${row['sales_amount']:>12,.2f}")
        elif choice == "4":
            print("\n📅 MONTHLY SALES TRENDS:")
            mt = analyzer.monthly_trends()
            total = mt["total_sales"].sum()
            for _, row in mt.iterrows():
                pct = row["total_sales"] / total * 100
                bar = "█" * int(pct / 1.5)
                print(f"  {row['month']:<12} ${row['total_sales']:>12,.2f} {bar}")
        elif choice == "5":
            print("\n📈 MONTHLY GROWTH RATES:")
            gr = analyzer.monthly_growth_rates()
            for _, row in gr.iterrows():
                growth = row["growth_rate"]
                arrow = "▲" if growth > 0 else "▼"
                print(f"  {row['month']:<12} ${row['total_sales']:>12,.2f} "
                      f"{arrow} {growth if pd.notna(growth) else 0.0:>7.1f}%")
        elif choice == "6":
            print("\n👥 CUSTOMER INSIGHTS:")
            cp = analyzer.customer_purchase_patterns()
            print(f"  - Total Customers: {cp['total_customers']:,}")
            print(f"  - Repeat Customers: {cp['repeat_customers']:,} "
                  f"({cp['repeat_rate']:.1f}%)")
            print(f"  - Average Customer Value: ${cp['avg_customer_value']:,.2f}")
            conc = analyzer.top_customer_concentration()
            print(f"  - Top {conc['top_customers']} customers generate "
                  f"{conc['top_revenue_share']:.1f}% of revenue")
            clv = analyzer.customer_lifetime_value()
            print(f"  - Customer Lifetime Value: ${clv['customer_lifetime_value']:,.2f}")
        elif choice == "7":
            print("\n🔮 SALES FORECAST (Moving Average):")
            fc = analyzer.moving_average_forecast()
            print(fc.to_string())
        elif choice == "8":
            print("\n💰 RECOMMENDATIONS:")
            recs = analyzer.recommendations()
            for i, rec in enumerate(recs, 1):
                print(f"  {i}. {rec}")
        elif choice == "9":
            print("\n🎨 GENERATING VISUALIZATIONS...")
            visualizer = Visualizer()
            visualizer.sales_trend_line(analyzer.monthly_trends())
            visualizer.category_pie(analyzer.sales_by_category())
            visualizer.monthly_sales_bar(analyzer.monthly_trends())
            visualizer.top_products_bar(analyzer.top_products(10))
            visualizer.forecast_chart(analyzer.moving_average_forecast())
        elif choice == "10":
            reporter = Reporter(analyzer)
            reporter.export_to_excel()
            reporter.export_csv()
        elif choice == "11":
            run_full_pipeline(data_path)
        else:
            print("Invalid choice. Please try again.")


def main():
    parser = argparse.ArgumentParser(
        description="Sales Data Analysis Dashboard"
    )
    parser.add_argument(
        "--data", default=DEFAULT_DATA_PATH,
        help=f"Path to sales data file (default: {DEFAULT_DATA_PATH})"
    )
    parser.add_argument(
        "--generate-data", action="store_true",
        help="Generate a sample sales dataset"
    )
    parser.add_argument(
        "--full", action="store_true",
        help="Run the full analysis pipeline automatically"
    )
    parser.add_argument(
        "--interactive", action="store_true",
        help="Run in interactive CLI menu mode"
    )
    args = parser.parse_args()

    # Generate sample data if not present or requested
    if args.generate_data or not os.path.exists(args.data):
        print("Generating sample sales data...")
        generate_sample_data(args.data)

    if args.full:
        run_full_pipeline(args.data)
    elif args.interactive:
        run_interactive_menu(args.data)
    else:
        # Default: run full pipeline
        run_full_pipeline(args.data)


if __name__ == "__main__":
    main()
