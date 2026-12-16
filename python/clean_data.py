"""Clean the FoodHub dataset and log every cleaning rule with rule IDs and row counts."""

from pathlib import Path
import pandas as pd

RAW_PATH = Path("data/raw/food_order.csv")
PROCESSED_PATH = Path("data/processed/foodhub_cleaned.csv")
LOG_PATH = Path("data/reports/foodhub_cleaning_log.csv")


def clean_foodhub(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Apply documented cleaning rules to a FoodHub DataFrame without altering the input.

    Returns (cleaned_df, log_df, metrics).
    """
    cleaned = df.copy()
    log_entries = []

    def add_log(rule_id: str, action: str, rows_affected: int, description: str) -> None:
        log_entries.append(
            {
                "rule_id": rule_id,
                "action": action,
                "rows_affected": int(rows_affected),
                "description": description,
            }
        )

    # FH-R01: Strip leading/trailing whitespace on text columns
    raw_names = cleaned["restaurant_name"].astype(str)
    for col in ["restaurant_name", "cuisine_type", "day_of_the_week", "rating"]:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(str).str.strip()
    names_changed = int((raw_names != cleaned["restaurant_name"]).sum())
    add_log(
        "FH-R01",
        "standardized_text",
        names_changed,
        "Stripped leading/trailing spaces on text columns (count shows changed restaurant_name rows).",
    )

    # FH-R02: Remove exact duplicate rows
    exact_dups = int(cleaned.duplicated(keep="first").sum())
    if exact_dups > 0:
        cleaned = cleaned.drop_duplicates(keep="first").reset_index(drop=True)
    add_log(
        "FH-R02",
        "removed_exact_duplicates",
        exact_dups,
        "Removed exact duplicate rows across all columns (keep='first').",
    )

    # FH-R03: Flag repeated order_id rows (same order_id with differing values)
    dup_id_mask = cleaned.duplicated(subset=["order_id"], keep=False)
    cleaned["flag_repeated_order_id"] = dup_id_mask.astype(int)
    add_log(
        "FH-R03",
        "flagged_repeated_id",
        int(dup_id_mask.sum()),
        "Flagged rows sharing a repeated order_id after exact-duplicate removal.",
    )

    # FH-R04: Convert rating to numeric ('Not given' -> NaN, never 0) and flag missing ratings
    cleaned["rating"] = pd.to_numeric(cleaned["rating"], errors="coerce")
    rating_missing_mask = cleaned["rating"].isna()
    cleaned["flag_rating_missing"] = rating_missing_mask.astype(int)
    add_log(
        "FH-R04",
        "converted_to_numeric_and_flagged",
        int(rating_missing_mask.sum()),
        "Converted non-numeric ratings ('Not given') to NaN (never 0) and set flag_rating_missing.",
    )

    # FH-R05: Flag extreme delivery_time values using Tukey IQR fences (computed from data)
    q1 = float(cleaned["delivery_time"].quantile(0.25))
    q3 = float(cleaned["delivery_time"].quantile(0.75))
    iqr = q3 - q1
    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr
    extreme_mask = (
        (cleaned["delivery_time"] <= 0)
        | (cleaned["delivery_time"] < lower_fence)
        | (cleaned["delivery_time"] > upper_fence)
    )
    cleaned["flag_extreme_delivery"] = extreme_mask.astype(int)
    add_log(
        "FH-R05",
        "flagged_extreme_delivery",
        int(extreme_mask.sum()),
        f"Flagged extreme delivery_time outside Tukey IQR bounds [{lower_fence:.1f}, {upper_fence:.1f}] min.",
    )

    # FH-R06: Compute 75th percentile threshold in code and add delay flag
    p75_delivery = float(cleaned["delivery_time"].quantile(0.75))
    delay_mask = cleaned["delivery_time"] > p75_delivery
    cleaned["is_delayed"] = delay_mask.astype(int)
    add_log(
        "FH-R06",
        "derived_delay_flag",
        int(delay_mask.sum()),
        f"Flagged delayed orders where delivery_time > 75th percentile ({p75_delivery:.2f} min).",
    )

    # FH-R07: Derive total_time_minutes (prep + delivery)
    cleaned["total_time_minutes"] = (
        cleaned["food_preparation_time"] + cleaned["delivery_time"]
    )
    add_log(
        "FH-R07",
        "derived_total_time",
        len(cleaned),
        "Computed total_time_minutes = food_preparation_time + delivery_time.",
    )

    log_df = pd.DataFrame(log_entries)
    metrics = {
        "rows_in": len(df),
        "rows_out": len(cleaned),
        "p75_delivery_time": p75_delivery,
        "delayed_orders": int(cleaned["is_delayed"].sum()),
        "delay_share_pct": round(100.0 * cleaned["is_delayed"].mean(), 2),
        "missing_ratings": int(cleaned["flag_rating_missing"].sum()),
        "unique_restaurants": int(cleaned["restaurant_name"].nunique()),
    }
    return cleaned, log_df, metrics


def main() -> None:
    """Load raw FoodHub CSV, clean it, and write cleaned CSV and cleaning log."""
    raw_df = pd.read_csv(RAW_PATH)
    cleaned_df, log_df, metrics = clean_foodhub(raw_df)

    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    cleaned_df.to_csv(PROCESSED_PATH, index=False)
    log_df.to_csv(LOG_PATH, index=False)

    print("=== FOODHUB CLEANING SUMMARY ===")
    for k, v in metrics.items():
        print(f"{k}: {v}")

    print("\n=== CLEANING LOG ===")
    print(log_df.to_string(index=False))
    print(f"\nSaved cleaned dataset to: {PROCESSED_PATH}")
    print(f"Saved cleaning log to:    {LOG_PATH}")


if __name__ == "__main__":
    main()
