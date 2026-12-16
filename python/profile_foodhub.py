"""Profile the raw FoodHub dataset (data/raw/food_order.csv) without modifying it."""

import pandas as pd

RAW_PATH = "data/raw/food_order.csv"


def profile_foodhub(path: str = RAW_PATH) -> None:
    """Check shape, missing-value text, duplicates, value counts, and numeric ranges."""
    df = pd.read_csv(path)

    print("=== 1. SHAPE ===")
    print(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")

    print("\n=== 2. STANDARD NULLS (isna) ===")
    print(df.isna().sum())

    print("\n=== 3. MISSING-VALUE TEXT & WHITESPACE CHECK ===")
    str_cols = df.select_dtypes(include=["object", "string"]).columns
    suspicious_tokens = {"not given", "na", "n/a", "nan", "null", "none", "-", ""}
    for col in str_cols:
        series = df[col].astype(str)
        lowered = series.str.strip().str.lower()
        found = lowered[lowered.isin(suspicious_tokens)]
        if not found.empty:
            print(f"Column '{col}' suspicious text counts:")
            print(df.loc[found.index, col].value_counts())

        has_edge_spaces = (series != series.str.strip()).sum()
        if has_edge_spaces > 0:
            print(f"Column '{col}' rows with leading/trailing spaces: {has_edge_spaces}")

    print("\n=== 4. DUPLICATES ===")
    print(f"Exact duplicate rows: {df.duplicated().sum()}")
    print(f"Duplicate order_id count: {df['order_id'].duplicated().sum()}")

    print("\n=== 5. RATING VALUE COUNTS ===")
    print(df["rating"].value_counts(dropna=False))

    print("\n=== 6. CATEGORICAL VALUE COUNTS ===")
    print("day_of_the_week:")
    print(df["day_of_the_week"].value_counts(dropna=False))
    print("\ncuisine_type:")
    print(df["cuisine_type"].value_counts(dropna=False))
    print(f"\nUnique restaurant_name (raw): {df['restaurant_name'].nunique()}")
    print(f"Unique restaurant_name (stripped): {df['restaurant_name'].str.strip().nunique()}")

    print("\n=== 7. NUMERIC RANGES ===")
    num_cols = ["cost_of_the_order", "food_preparation_time", "delivery_time"]
    print(df[num_cols].agg(["min", "median", "mean", "max"]).round(4))


if __name__ == "__main__":
    profile_foodhub()
