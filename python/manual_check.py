"""Manual verification list of individual delivery times for five FoodHub restaurants."""

from pathlib import Path
import pandas as pd

CLEAN_PATH = Path("data/processed/foodhub_cleaned.csv")
REPORT_CSV = Path("data/reports/manual_check_5_restaurants.csv")

TARGET_RESTAURANTS = [
    "Momoya",
    "Rubirosa",
    "Blue Ribbon Sushi Bar & Grill",
    "Han Dynasty",
    "TAO",
]


def run_manual_check() -> None:
    """List every delivery_time for each target restaurant and verify count, sum, and average."""
    df = pd.read_csv(CLEAN_PATH)
    REPORT_CSV.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for name in TARGET_RESTAURANTS:
        sub = df[df["restaurant_name"] == name].sort_values("order_id")
        times = sub["delivery_time"].astype(int).tolist()
        order_count = len(times)
        total_sum = sum(times)
        avg = total_sum / order_count

        rows.append(
            {
                "restaurant_name": name,
                "orders": order_count,
                "delivery_time_sum": total_sum,
                "average_delivery_time": round(avg, 4),
                "individual_delivery_times": ", ".join(map(str, times)),
            }
        )

        print(f"=== {name} ===")
        print(f"Orders: {order_count} | Sum: {total_sum} | Average: {avg:.4f}")
        print("Delivery times:", " + ".join(map(str, times)), f"= {total_sum}")
        print()

    summary_df = pd.DataFrame(rows)
    summary_df.to_csv(REPORT_CSV, index=False)
    print(f"Saved manual check table to: {REPORT_CSV}")


if __name__ == "__main__":
    run_manual_check()
