"""Generate sql/02_staging_load.sql from data/raw/food_order.csv without altering raw data."""

from pathlib import Path
import pandas as pd

RAW_PATH = Path("data/raw/food_order.csv")
OUT_SQL = Path("sql/02_staging_load.sql")


def sql_str(val: str) -> str:
    """Escape single quotes for Oracle SQL string literals."""
    return "'" + str(val).replace("'", "''") + "'"


def generate_staging_sql() -> None:
    """Write Oracle INSERT statements for all 1,898 raw rows into sql/02_staging_load.sql."""
    df = pd.read_csv(RAW_PATH)
    OUT_SQL.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "-- ============================================================================",
        "-- Phase 8 (P8) - Step 2: Staging Load (1,898 raw FoodHub rows)",
        "-- Generated directly from data/raw/food_order.csv",
        "-- ============================================================================",
        "SET DEFINE OFF;",
        "TRUNCATE TABLE stg_foodhub_orders;",
        "",
    ]

    for idx, row in df.iterrows():
        stmt = (
            "INSERT INTO stg_foodhub_orders "
            "(order_id, customer_id, restaurant_name, cuisine_type, cost_of_the_order, "
            "day_of_the_week, rating, food_preparation_time, delivery_time) VALUES ("
            f"{int(row['order_id'])}, "
            f"{int(row['customer_id'])}, "
            f"{sql_str(row['restaurant_name'])}, "
            f"{sql_str(row['cuisine_type'])}, "
            f"{float(row['cost_of_the_order']):.2f}, "
            f"{sql_str(row['day_of_the_week'])}, "
            f"{sql_str(row['rating'])}, "
            f"{int(row['food_preparation_time'])}, "
            f"{int(row['delivery_time'])});"
        )
        lines.append(stmt)
        if (idx + 1) % 500 == 0:
            lines.append("COMMIT;")

    lines.append("COMMIT;")
    lines.append("SELECT COUNT(*) AS staging_rows_loaded FROM stg_foodhub_orders;")

    OUT_SQL.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {OUT_SQL} with {len(df)} INSERT statements.")


if __name__ == "__main__":
    generate_staging_sql()
