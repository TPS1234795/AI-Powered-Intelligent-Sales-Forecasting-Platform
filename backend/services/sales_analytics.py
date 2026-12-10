
from pathlib import Path

import pandas as pd


DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "superstoreSales.csv"
)


def load_sales_data():
    """Load and validate Superstore sales data."""

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH, encoding="latin1")

    required_columns = {
        "Sales",
        "Profit",
        "Product Category",
        "Product Sub-Category",
        "Product Name",
        "Region"
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(
            f"Dataset is missing columns: {missing}"
        )

    for column in ["Sales", "Profit"]:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    df = df.dropna(
        subset=[
            "Sales",
            "Profit",
            "Product Category",
            "Product Sub-Category",
            "Product Name",
            "Region"
        ]
    )

    return df


def summarize_group(df, column):
    """Calculate sales and profit by a selected group."""

    result = (
        df.groupby(column)
        .agg(
            total_sales=("Sales", "sum"),
            total_profit=("Profit", "sum"),
            total_orders=("Order ID", "nunique")
        )
        .reset_index()
        .sort_values("total_sales", ascending=False)
    )

    return [
        {
            column.lower().replace(" ", "_"): str(row[column]),
            "total_sales": round(float(row["total_sales"]), 2),
            "total_profit": round(float(row["total_profit"]), 2),
            "total_orders": int(row["total_orders"])
        }
        for _, row in result.iterrows()
    ]


def get_sales_analytics():
    """Generate product-wise and region-wise analytics."""

    df = load_sales_data()

    return {
        "total_records": int(len(df)),
        "total_sales": round(float(df["Sales"].sum()), 2),
        "total_profit": round(float(df["Profit"].sum()), 2),

        "category_performance": summarize_group(
            df, "Product Category"
        ),

        "subcategory_performance": summarize_group(
            df, "Product Sub-Category"
        ),

        "region_performance": summarize_group(
            df, "Region"
        ),

        "top_10_products": summarize_group(
            df, "Product Name"
        )[:10]
    }
