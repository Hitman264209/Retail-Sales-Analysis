"""
analysis.py
-----------
Cleans the raw retail sales data and runs exploratory analysis, saving
each chart as a PNG in charts/ and printing key stats to the console.

This is the script version of the analysis; the same logic is presented
step-by-step with commentary in retail_sales_analysis.ipynb for the
portfolio-friendly notebook view.
"""

import matplotlib
matplotlib.use("Agg")  # headless rendering, no display needed

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid")
CHART_DIR = "/home/claude/retail_sales_analysis/charts"


def load_and_clean(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)

    # 1. Drop exact duplicate rows
    before = len(df)
    df = df.drop_duplicates()
    print(f"Removed {before - len(df)} duplicate rows.")

    # 2. Normalize category casing
    df["category"] = df["category"].str.title()

    # 3. Fill missing region/payment_method with 'Unknown' rather than dropping
    #    (dropping would lose otherwise-valid revenue data)
    df["region"] = df["region"].fillna("Unknown")
    df["payment_method"] = df["payment_method"].fillna("Unknown")

    # 4. Parse dates
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    df["day_of_week"] = df["order_date"].dt.day_name()

    # 5. Separate refunds (negative quantity) from actual sales, but keep both
    #    for reference. Revenue = quantity * unit_price (refunds subtract naturally).
    df["revenue"] = df["quantity"] * df["unit_price"]
    df["is_refund"] = df["quantity"] < 0

    return df


def summary_stats(df: pd.DataFrame):
    print("\n--- Summary ---")
    print(f"Total orders: {len(df)}")
    print(f"Date range: {df['order_date'].min().date()} to {df['order_date'].max().date()}")
    print(f"Total net revenue: Rs {df['revenue'].sum():,.2f}")
    print(f"Refund orders: {df['is_refund'].sum()} ({df['is_refund'].mean()*100:.1f}%)")
    print(f"Average order value: Rs {df[~df['is_refund']]['revenue'].mean():,.2f}")


def chart_monthly_revenue(df: pd.DataFrame):
    monthly = df.groupby("month")["revenue"].sum().sort_index()
    plt.figure(figsize=(10, 5))
    monthly.plot(kind="line", marker="o", color="#1f6f4a")
    plt.title("Monthly Revenue Trend")
    plt.ylabel("Revenue (Rs)")
    plt.xlabel("Month")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"{CHART_DIR}/monthly_revenue.png", dpi=110)
    plt.close()


def chart_category_revenue(df: pd.DataFrame):
    cat = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
    plt.figure(figsize=(8, 5))
    sns.barplot(x=cat.values, y=cat.index, hue=cat.index, palette="crest", legend=False)
    plt.title("Revenue by Category")
    plt.xlabel("Revenue (Rs)")
    plt.tight_layout()
    plt.savefig(f"{CHART_DIR}/category_revenue.png", dpi=110)
    plt.close()


def chart_top_products(df: pd.DataFrame):
    top = df.groupby("product")["revenue"].sum().sort_values(ascending=False).head(10)
    plt.figure(figsize=(8, 5))
    sns.barplot(x=top.values, y=top.index, hue=top.index, palette="flare", legend=False)
    plt.title("Top 10 Products by Revenue")
    plt.xlabel("Revenue (Rs)")
    plt.tight_layout()
    plt.savefig(f"{CHART_DIR}/top_products.png", dpi=110)
    plt.close()


def chart_region_distribution(df: pd.DataFrame):
    region = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
    plt.figure(figsize=(7, 5))
    sns.barplot(x=region.index, y=region.values, hue=region.index, palette="viridis", legend=False)
    plt.title("Revenue by Region")
    plt.ylabel("Revenue (Rs)")
    plt.tight_layout()
    plt.savefig(f"{CHART_DIR}/region_revenue.png", dpi=110)
    plt.close()


def chart_day_of_week(df: pd.DataFrame):
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow = df.groupby("day_of_week")["revenue"].sum().reindex(order)
    plt.figure(figsize=(8, 5))
    sns.barplot(x=dow.index, y=dow.values, hue=dow.index, palette="mako", legend=False)
    plt.title("Revenue by Day of Week")
    plt.ylabel("Revenue (Rs)")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(f"{CHART_DIR}/day_of_week_revenue.png", dpi=110)
    plt.close()


def chart_payment_methods(df: pd.DataFrame):
    pm = df["payment_method"].value_counts()
    plt.figure(figsize=(7, 7))
    plt.pie(pm.values, labels=pm.index, autopct="%1.1f%%",
            colors=sns.color_palette("Set2"))
    plt.title("Orders by Payment Method")
    plt.tight_layout()
    plt.savefig(f"{CHART_DIR}/payment_methods.png", dpi=110)
    plt.close()


def main():
    df = load_and_clean("/home/claude/retail_sales_analysis/data/retail_sales_raw.csv")
    summary_stats(df)

    chart_monthly_revenue(df)
    chart_category_revenue(df)
    chart_top_products(df)
    chart_region_distribution(df)
    chart_day_of_week(df)
    chart_payment_methods(df)

    df.to_csv("/home/claude/retail_sales_analysis/data/retail_sales_clean.csv", index=False)
    print("\nCharts saved to charts/. Clean data saved to data/retail_sales_clean.csv")


if __name__ == "__main__":
    main()
