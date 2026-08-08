"""
analyzer.py - Perform basic and advanced sales analysis.
Calculates key metrics, trends, customer insights, and forecasts.
"""

import pandas as pd
import numpy as np


class SalesAnalyzer:
    """Perform comprehensive sales data analysis."""

    def __init__(self, data=None):
        self.data = data
        self.results = {}

    def set_data(self, data):
        """Set the data to analyze."""
        self.data = data.copy()
        return self

    # ------------------------------------------------------------------
    # Basic Analysis
    # ------------------------------------------------------------------
    def basic_statistics(self):
        """Calculate basic statistics about sales."""
        if self.data is None:
            raise ValueError("No data set for analysis.")

        stats = {
            "total_sales": float(self.data["sales_amount"].sum()),
            "total_orders": int(len(self.data)),
            "average_order_value": float(self.data["sales_amount"].mean()),
            "unique_customers": int(self.data["customer_id"].nunique())
            if "customer_id" in self.data.columns
            else None,
            "unique_products": int(self.data["product_name"].nunique())
            if "product_name" in self.data.columns
            else None,
            "total_quantity": float(self.data["quantity"].sum())
            if "quantity" in self.data.columns
            else None,
            "min_sale": float(self.data["sales_amount"].min()),
            "max_sale": float(self.data["sales_amount"].max()),
            "std_sale": float(self.data["sales_amount"].std()),
        }
        self.results["basic_stats"] = stats
        return stats

    def sales_by_category(self):
        """Calculate total sales by product category."""
        if self.data is None:
            raise ValueError("No data set for analysis.")

        result = (
            self.data.groupby("category")["sales_amount"]
            .sum()
            .sort_values(ascending=False)
            .reset_index()
        )
        result["percentage"] = (
            result["sales_amount"] / result["sales_amount"].sum() * 100
        )
        self.results["sales_by_category"] = result
        return result

    def top_products(self, n=10):
        """Find the top selling products."""
        if self.data is None:
            raise ValueError("No data set for analysis.")

        result = (
            self.data.groupby("product_name")["sales_amount"]
            .sum()
            .sort_values(ascending=False)
            .head(n)
            .reset_index()
        )
        self.results["top_products"] = result
        return result

    def monthly_trends(self):
        """Analyze sales trends over time by month."""
        if self.data is None:
            raise ValueError("No data set for analysis.")

        df = self.data.copy()
        df["month"] = df["order_date"].dt.to_period("M")
        result = (
            df.groupby("month")["sales_amount"]
            .sum()
            .reset_index(name="total_sales")
        )
        result["month"] = result["month"].astype(str)
        self.results["monthly_trends"] = result
        return result

    def peak_sales_periods(self):
        """Identify peak sales periods (by weekday and hour)."""
        if self.data is None:
            raise ValueError("No data set for analysis.")

        df = self.data.copy()
        df["weekday"] = df["order_date"].dt.day_name()

        # Peak by weekday
        by_weekday = (
            df.groupby("weekday")["sales_amount"]
            .sum()
            .sort_values(ascending=False)
        )

        # Peak day of month
        df["day"] = df["order_date"].dt.day
        by_day = (
            df.groupby("day")["sales_amount"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
        )

        result = {"by_weekday": by_weekday, "top_days": by_day}
        self.results["peak_periods"] = result
        return result

    # ------------------------------------------------------------------
    # Advanced Analysis
    # ------------------------------------------------------------------
    def monthly_growth_rates(self):
        """Calculate month-over-month sales growth rates."""
        if self.data is None:
            raise ValueError("No data set for analysis.")

        monthly = self.monthly_trends()
        monthly["growth_rate"] = monthly["total_sales"].pct_change() * 100
        self.results["monthly_growth"] = monthly
        return monthly

    def customer_purchase_patterns(self):
        """Analyze customer purchase patterns."""
        if self.data is None:
            raise ValueError("No data set for analysis.")

        customer_stats = (
            self.data.groupby("customer_id")
            .agg(
                total_spend=("sales_amount", "sum"),
                order_count=("order_date", "count"),
                avg_order_value=("sales_amount", "mean"),
            )
            .reset_index()
        )

        # Repeat customers (more than 1 order)
        repeat_customers = customer_stats[
            customer_stats["order_count"] > 1
        ]

        # Customer segments based on total spend
        def segment(spend):
            if spend >= customer_stats["total_spend"].quantile(0.75):
                return "High Value"
            elif spend >= customer_stats["total_spend"].quantile(0.5):
                return "Medium Value"
            else:
                return "Low Value"

        customer_stats["segment"] = customer_stats["total_spend"].apply(segment)

        result = {
            "customer_stats": customer_stats,
            "repeat_customers": len(repeat_customers),
            "total_customers": len(customer_stats),
            "repeat_rate": len(repeat_customers) / len(customer_stats) * 100,
            "avg_customer_value": float(customer_stats["total_spend"].mean()),
        }
        self.results["customer_patterns"] = result
        return result

    def top_customer_concentration(self, top_pct=0.10):
        """Calculate what % of revenue top customers generate."""
        if self.data is None:
            raise ValueError("No data set for analysis.")

        customer_stats = (
            self.data.groupby("customer_id")["sales_amount"]
            .sum()
            .sort_values(ascending=False)
            .reset_index()
        )
        total = customer_stats["sales_amount"].sum()
        top_n = max(1, int(len(customer_stats) * top_pct))
        top_revenue = customer_stats.head(top_n)["sales_amount"].sum()
        concentration = top_revenue / total * 100

        result = {
            "top_customers": top_n,
            "total_customers": len(customer_stats),
            "top_revenue_share": concentration,
        }
        self.results["concentration"] = result
        return result

    def moving_average_forecast(self, window=3, periods=6):
        """
        Generate sales forecast using simple moving average.

        Parameters
        ----------
        window : int
            Number of periods for the moving average window.
        periods : int
            Number of future periods to forecast.

        Returns
        -------
        pandas.DataFrame
            Historical and forecasted sales.
        """
        if self.data is None:
            raise ValueError("No data set for analysis.")

        monthly = self.monthly_trends()
        monthly["moving_avg"] = (
            monthly["total_sales"].rolling(window=window).mean()
        )

        # Forecast future periods
        last_index = range(len(monthly))
        forecasts = []
        last_value = monthly["moving_avg"].dropna().iloc[-1]

        for i in range(periods):
            forecasts.append(last_value)

        # Build forecast series
        last_month = pd.Period(monthly["month"].iloc[-1])
        future_months = [str(last_month + (i + 1)) for i in range(periods)]

        forecast_df = pd.DataFrame(
            {
                "month": future_months,
                "total_sales": forecasts,
                "forecast": True,
            }
        )

        monthly["forecast"] = False
        result = pd.concat(
            [monthly[["month", "total_sales", "moving_avg", "forecast"]],
             forecast_df],
            ignore_index=True,
        )
        self.results["forecast"] = result
        return result

    def cohort_analysis(self):
        """Perform simple cohort analysis based on first purchase month."""
        if self.data is None:
            raise ValueError("No data set for analysis.")

        df = self.data.copy()
        df["order_month"] = df["order_date"].dt.to_period("M")

        # First purchase month per customer
        first_purchase = (
            df.groupby("customer_id")["order_month"]
            .min()
            .reset_index()
            .rename(columns={"order_month": "cohort"})
        )
        df = df.merge(first_purchase, on="customer_id")

        # Cohort index (months since first purchase)
        df["cohort_index"] = (df["order_month"] - df["cohort"]).apply(lambda x: x.n)

        # Cohort retention table
        cohort_data = (
            df.groupby(["cohort", "cohort_index"])
            .agg(customers=("customer_id", "nunique"), sales=("sales_amount", "sum"))
            .reset_index()
        )

        # Pivot for retention
        cohort_pivot = cohort_data.pivot_table(
            index="cohort",
            columns="cohort_index",
            values="customers",
        )

        cohort_size = cohort_pivot.iloc[:, 0]
        retention = cohort_pivot.divide(cohort_size, axis=0) * 100

        result = {
            "cohort_pivot": cohort_pivot,
            "retention": retention,
        }
        self.results["cohort"] = result
        return result

    def customer_lifetime_value(self):
        """Calculate customer lifetime value metrics."""
        if self.data is None:
            raise ValueError("No data set for analysis.")

        patterns = self.customer_purchase_patterns()
        customer_stats = patterns["customer_stats"]

        # Average purchase frequency (orders per customer)
        avg_frequency = customer_stats["order_count"].mean()

        # Average order value across all orders
        avg_aov = self.data["sales_amount"].mean()

        # Average customer lifetime (assume 12 months based on data period)
        avg_lifetime_months = 12

        clv = avg_aov * avg_frequency * avg_lifetime_months

        result = {
            "avg_frequency": avg_frequency,
            "avg_order_value": avg_aov,
            "avg_lifetime_months": avg_lifetime_months,
            "customer_lifetime_value": clv,
            "avg_customer_value": patterns["avg_customer_value"],
        }
        self.results["clv"] = result
        return result

    def recommendations(self):
        """Generate business recommendations based on analyses."""
        if self.data is None:
            raise ValueError("No data set for analysis.")

        recommendations = []

        # Category insights
        cat = self.sales_by_category()
        top_category = cat.iloc[0]
        recommendations.append(
            f"Focus marketing on {top_category['category']} category "
            f"which generates {top_category['percentage']:.1f}% of revenue."
        )

        # Customer retention
        patterns = self.customer_purchase_patterns()
        if patterns["repeat_rate"] < 30:
            recommendations.append(
                "Improve customer retention programs - "
                f"repeat customer rate is only {patterns['repeat_rate']:.1f}%."
            )

        # Seasonality
        monthly = self.monthly_trends()
        q4 = monthly.iloc[-3:]["total_sales"].mean()
        overall = monthly["total_sales"].mean()
        if q4 > overall:
            recommendations.append(
                "Consider seasonal promotions in Q4 - "
                "Q4 sales exceed the annual monthly average."
            )

        # Top products
        top_products = self.top_products(5)
        rec = "Expand product range in high-performing categories: "
        rec += ", ".join(top_products["product_name"].head(3).tolist())
        recommendations.append(rec)

        # Concentration
        conc = self.top_customer_concentration()
        if conc["top_revenue_share"] > 40:
            recommendations.append(
                f"Diversify customer base - top {conc['top_customers']} customers "
                f"generate {conc['top_revenue_share']:.1f}% of revenue "
                "(customer concentration risk)."
            )

        return recommendations
