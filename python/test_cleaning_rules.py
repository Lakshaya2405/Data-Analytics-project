"""Test FoodHub cleaning rules on a separate test copy with three labelled planted rows."""

from pathlib import Path
import pandas as pd

from clean_data import clean_foodhub

RAW_PATH = Path("data/raw/food_order.csv")
PLANTED_ROWS_PATH = Path("data/reports/test_planted_rows.csv")
TEST_OUTPUT_PATH = Path("data/processed/test_foodhub_cleaned.csv")
TEST_LOG_PATH = Path("data/reports/test_foodhub_cleaning_log.csv")


def build_planted_rows(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Create 3 explicitly labelled test rows without modifying raw_df."""
    # Row A: 150-minute extreme delivery with a unique synthetic order_id
    extreme_row = raw_df.iloc[0].copy()
    extreme_row["order_id"] = int(raw_df["order_id"].max()) + 1001
    extreme_row["delivery_time"] = 150
    extreme_row["test_label"] = "PLANTED_EXTREME_150MIN"

    # Row B: Exact copy of a real order (row 0)
    exact_dup_row = raw_df.iloc[0].copy()
    exact_dup_row["test_label"] = "PLANTED_EXACT_DUPLICATE"

    # Row C: Real order ID (row 1) with a changed rating
    changed_rating_row = raw_df.iloc[1].copy()
    original_rating = str(changed_rating_row["rating"]).strip()
    changed_rating_row["rating"] = "3" if original_rating != "3" else "5"
    changed_rating_row["test_label"] = "PLANTED_REPEATED_ID_CHANGED_RATING"

    return pd.DataFrame([extreme_row, exact_dup_row, changed_rating_row])


def run_tests() -> None:
    """Run clean_foodhub on raw + planted test rows and assert expected rule counts."""
    raw_df = pd.read_csv(RAW_PATH)
    planted_df = build_planted_rows(raw_df)

    # Keep planted rows documented separately from real data
    PLANTED_ROWS_PATH.parent.mkdir(parents=True, exist_ok=True)
    planted_df.to_csv(PLANTED_ROWS_PATH, index=False)

    # Combine in a separate test copy (real foodhub_cleaned.csv is untouched)
    test_input_df = pd.concat(
        [raw_df, planted_df[raw_df.columns]], ignore_index=True
    )

    cleaned_test_df, test_log_df, metrics = clean_foodhub(test_input_df)

    TEST_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaned_test_df.to_csv(TEST_OUTPUT_PATH, index=False)
    test_log_df.to_csv(TEST_LOG_PATH, index=False)

    rule_counts = dict(zip(test_log_df["rule_id"], test_log_df["rows_affected"]))

    assert rule_counts["FH-R02"] == 1, f"Expected 1 exact dup removed, got {rule_counts['FH-R02']}"
    assert rule_counts["FH-R03"] == 2, f"Expected 2 repeated-ID rows flagged, got {rule_counts['FH-R03']}"
    assert rule_counts["FH-R05"] == 1, f"Expected 1 extreme delivery row flagged, got {rule_counts['FH-R05']}"
    assert len(cleaned_test_df) == len(raw_df) + 2, f"Expected {len(raw_df) + 2} rows out, got {len(cleaned_test_df)}"

    print("=== P4 TEST SUMMARY (SEPARATE TEST COPY) ===")
    print(f"Real rows: {len(raw_df)}, Planted rows: {len(planted_df)}, Test input rows: {len(test_input_df)}")
    print(f"Test output rows after cleaning: {metrics['rows_out']}")
    print(f"Exact duplicates removed (FH-R02): {rule_counts['FH-R02']}")
    print(f"Repeated order_id rows flagged (FH-R03): {rule_counts['FH-R03']}")
    print(f"Extreme delivery rows flagged (FH-R05): {rule_counts['FH-R05']}")

    print("\n=== PLANTED TEST ROWS ===")
    print(planted_df[["test_label", "order_id", "restaurant_name", "rating", "delivery_time"]].to_string(index=False))

    print("\n=== FLAGGED ROWS IN TEST OUTPUT ===")
    flagged = cleaned_test_df[
        (cleaned_test_df["flag_repeated_order_id"] == 1)
        | (cleaned_test_df["flag_extreme_delivery"] == 1)
    ]
    print(
        flagged[
            ["order_id", "restaurant_name", "rating", "delivery_time", "flag_repeated_order_id", "flag_extreme_delivery"]
        ].to_string(index=False)
    )
    print("\nALL P4 ASSERTIONS PASSED!")


if __name__ == "__main__":
    run_tests()
