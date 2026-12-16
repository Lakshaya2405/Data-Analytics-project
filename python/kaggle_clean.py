"""Clean the Kaggle food delivery dataset and log every cleaning rule with rule IDs and row counts."""

from pathlib import Path
import numpy as np
import pandas as pd

RAW_PATH = Path("data/raw/kaggle_train.csv")
PROCESSED_PATH = Path("data/processed/kaggle_cleaned.csv")
LOG_PATH = Path("data/reports/kaggle_cleaning_log.csv")

INDIA_LAT_MIN, INDIA_LAT_MAX = 6.0, 38.0
INDIA_LON_MIN, INDIA_LON_MAX = 68.0, 98.0


def haversine_km(lat1: pd.Series, lon1: pd.Series, lat2: pd.Series, lon2: pd.Series) -> np.ndarray:
    """Calculate great-circle Haversine distance in kilometers."""
    r_earth = 6371.0
    lat1_r, lon1_r, lat2_r, lon2_r = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2_r - lat1_r
    dlon = lon2_r - lon1_r
    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1_r) * np.cos(lat2_r) * np.sin(dlon / 2.0) ** 2
    c = 2.0 * np.arcsin(np.sqrt(a))
    return r_earth * c


def clean_kaggle(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Clean raw Kaggle food delivery data and return (cleaned_df, log_df, metrics)."""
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

    # KG-R01: Strip whitespace from all text columns
    str_cols = cleaned.select_dtypes(include=["object", "string"]).columns.tolist()
    trimmed_rows = 0
    for col in str_cols:
        before = cleaned[col].astype(str)
        after = before.str.strip()
        trimmed_rows += int((before != after).sum())
        cleaned[col] = after
    add_log(
        "KG-R01",
        "stripped_whitespace",
        trimmed_rows,
        "Stripped leading/trailing spaces across text columns (count = modified cell values).",
    )

    # KG-R02: Remove "(min) " prefix from Time_taken(min) and convert to numeric
    has_min_prefix = cleaned["Time_taken(min)"].str.contains(r"\(min\)", regex=True, na=False)
    cleaned["time_taken_min"] = pd.to_numeric(
        cleaned["Time_taken(min)"].str.replace(r"\(min\)\s*", "", regex=True).str.strip(),
        errors="coerce",
    )
    add_log(
        "KG-R02",
        "removed_min_prefix",
        int(has_min_prefix.sum()),
        "Removed '(min) ' prefix from Time_taken(min) and converted to numeric time_taken_min.",
    )

    # KG-R03: Remove "conditions " prefix from Weatherconditions
    has_cond_prefix = cleaned["Weatherconditions"].str.startswith("conditions ", na=False)
    cleaned["weather_conditions"] = (
        cleaned["Weatherconditions"].str.replace(r"^conditions\s+", "", regex=True).str.strip()
    )
    add_log(
        "KG-R03",
        "removed_conditions_prefix",
        int(has_cond_prefix.sum()),
        "Removed 'conditions ' prefix from Weatherconditions into weather_conditions.",
    )

    # KG-R04: Treat literal "NaN" strings as missing (np.nan)
    nan_rows_mask = pd.Series(False, index=cleaned.index)
    check_cols = cleaned.select_dtypes(include=["object", "string"]).columns.tolist()
    for col in check_cols:
        is_nan_str = cleaned[col].str.strip().str.lower().isin(["nan", "none", ""])
        nan_rows_mask = nan_rows_mask | is_nan_str
        cleaned.loc[is_nan_str, col] = np.nan
    add_log(
        "KG-R04",
        "standardized_nan_strings",
        int(nan_rows_mask.sum()),
        "Replaced literal 'NaN' / empty strings with true missing values (NaN); count = rows with >=1 affected column.",
    )

    # KG-R05: Convert numeric-stored-as-text columns
    for col in ["Delivery_person_Age", "Delivery_person_Ratings", "multiple_deliveries"]:
        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")
    add_log(
        "KG-R05",
        "converted_numeric_columns",
        len(cleaned),
        "Converted Delivery_person_Age, Delivery_person_Ratings, and multiple_deliveries to numeric.",
    )

    # KG-R06: Set ratings above 5 to missing
    above_5_mask = cleaned["Delivery_person_Ratings"] > 5.0
    cleaned["flag_rating_above_5"] = above_5_mask.fillna(False).astype(int)
    cleaned.loc[above_5_mask, "Delivery_person_Ratings"] = np.nan
    add_log(
        "KG-R06",
        "nullified_invalid_ratings",
        int(above_5_mask.sum()),
        "Set Delivery_person_Ratings > 5 to missing (NaN) and flagged in flag_rating_above_5.",
    )

    # KG-R07: Compute distance_km and set to missing where coordinates fall outside India
    in_india = (
        cleaned["Restaurant_latitude"].between(INDIA_LAT_MIN, INDIA_LAT_MAX)
        & cleaned["Delivery_location_latitude"].between(INDIA_LAT_MIN, INDIA_LAT_MAX)
        & cleaned["Restaurant_longitude"].between(INDIA_LON_MIN, INDIA_LON_MAX)
        & cleaned["Delivery_location_longitude"].between(INDIA_LON_MIN, INDIA_LON_MAX)
    )
    cleaned["flag_coords_outside_india"] = (~in_india).astype(int)
    cleaned["distance_km"] = np.nan
    cleaned.loc[in_india, "distance_km"] = haversine_km(
        cleaned.loc[in_india, "Restaurant_latitude"],
        cleaned.loc[in_india, "Restaurant_longitude"],
        cleaned.loc[in_india, "Delivery_location_latitude"],
        cleaned.loc[in_india, "Delivery_location_longitude"],
    ).round(3)
    add_log(
        "KG-R07",
        "nullified_outside_india_distance",
        int((~in_india).sum()),
        f"Set distance_km to missing where coordinates fall outside India (lat [{INDIA_LAT_MIN},{INDIA_LAT_MAX}], lon [{INDIA_LON_MIN},{INDIA_LON_MAX}]).",
    )

    # KG-R08: Parse Order_Date and derive day_type (Weekday vs Weekend)
    order_dt = pd.to_datetime(cleaned["Order_Date"], format="%d-%m-%Y", errors="coerce")
    cleaned["order_day_name"] = order_dt.dt.day_name()
    cleaned["day_type"] = np.where(order_dt.dt.dayofweek >= 5, "Weekend", "Weekday")
    add_log(
        "KG-R08",
        "derived_day_type",
        int(order_dt.notna().sum()),
        "Parsed Order_Date (%d-%m-%Y) to derive order_day_name and day_type (Weekday vs Weekend).",
    )

    # KG-R09: Compute 75th percentile of time_taken_min in code and set delay flag
    p75_time = float(cleaned["time_taken_min"].quantile(0.75))
    delay_mask = cleaned["time_taken_min"] > p75_time
    cleaned["is_delayed"] = delay_mask.astype(int)
    add_log(
        "KG-R09",
        "derived_delay_flag",
        int(delay_mask.sum()),
        f"Flagged delayed orders where time_taken_min > 75th percentile ({p75_time:.2f} min).",
    )

    log_df = pd.DataFrame(log_entries)
    metrics = {
        "rows_in": len(df),
        "rows_out": len(cleaned),
        "p75_time_taken_min": p75_time,
        "delayed_orders": int(cleaned["is_delayed"].sum()),
        "delay_share_pct": round(100.0 * cleaned["is_delayed"].mean(), 2),
        "ratings_above_5_nullified": int(above_5_mask.sum()),
        "coords_outside_india": int((~in_india).sum()),
    }
    return cleaned, log_df, metrics


def main() -> None:
    """Load raw Kaggle CSV, clean it, and write cleaned CSV and cleaning log."""
    raw_df = pd.read_csv(RAW_PATH)
    cleaned_df, log_df, metrics = clean_kaggle(raw_df)

    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    cleaned_df.to_csv(PROCESSED_PATH, index=False)
    log_df.to_csv(LOG_PATH, index=False)

    print("=== KAGGLE CLEANING SUMMARY ===")
    for k, v in metrics.items():
        print(f"{k}: {v}")

    print("\n=== KAGGLE CLEANING LOG ===")
    print(log_df.to_string(index=False))
    print(f"\nSaved cleaned dataset to: {PROCESSED_PATH}")
    print(f"Saved cleaning log to:    {LOG_PATH}")


if __name__ == "__main__":
    main()
