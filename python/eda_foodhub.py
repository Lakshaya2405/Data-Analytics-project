"""Exploratory Data Analysis and visualizations for the cleaned FoodHub dataset."""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

CLEAN_PATH = Path("data/processed/foodhub_cleaned.csv")
CHARTS_DIR = Path("charts")
REPORTS_DIR = Path("data/reports")

sns.set_theme(style="whitegrid", context="notebook")


def compute_top10_restaurants(df: pd.DataFrame) -> pd.DataFrame:
    """Apply Rule 6: >= 10 rated orders, ranked by avg_rating DESC, rated_orders DESC, name ASC."""
    rest = (
        df.groupby("restaurant_name", as_index=False)
        .agg(
            total_orders=("order_id", "count"),
            rated_orders=("rating", "count"),
            avg_rating=("rating", "mean"),
            avg_delivery_time=("delivery_time", "mean"),
            delay_share_pct=("is_delayed", lambda s: 100.0 * s.mean()),
        )
    )
    eligible = rest[rest["rated_orders"] >= 10].copy()
    ranked = eligible.sort_values(
        by=["avg_rating", "rated_orders", "restaurant_name"],
        ascending=[False, False, True],
    ).reset_index(drop=True)
    ranked.insert(0, "rank", ranked.index + 1)
    return ranked.head(10)


def make_charts(df: pd.DataFrame, p75_delivery: float, top10: pd.DataFrame, spearman_res) -> None:
    """Generate FoodHub EDA charts with titles, labelled axes, and legends where needed."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Delivery time distribution + 75th percentile cutoff
    fig, ax = plt.subplots(figsize=(8.5, 5))
    sns.histplot(
        data=df,
        x="delivery_time",
        bins=range(int(df["delivery_time"].min()), int(df["delivery_time"].max()) + 2),
        kde=True,
        color="#2b6cb0",
        edgecolor="white",
        ax=ax,
        label="Orders",
    )
    median_dt = df["delivery_time"].median()
    ax.axvline(median_dt, color="#2f855a", linestyle="--", linewidth=2, label=f"Median ({median_dt:.1f} min)")
    ax.axvline(p75_delivery, color="#c53030", linestyle="-.", linewidth=2, label=f"75th Percentile Cutoff ({p75_delivery:.1f} min)")
    ax.set_title("FoodHub Delivery Time Distribution and Delay Threshold", fontsize=13, fontweight="bold")
    ax.set_xlabel("Delivery Time (minutes)")
    ax.set_ylabel("Number of Orders")
    ax.legend(title="Reference")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "fh_01_delivery_time_distribution.png", dpi=300)
    plt.close(fig)

    # 2. Weekday vs Weekend: Delivery Time & Delay Share
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    order_days = ["Weekday", "Weekend"]

    sns.boxplot(
        data=df,
        x="day_of_the_week",
        y="delivery_time",
        order=order_days,
        hue="day_of_the_week",
        palette={"Weekday": "#dd6b20", "Weekend": "#3182ce"},
        legend=False,
        ax=axes[0],
    )
    means = df.groupby("day_of_the_week")["delivery_time"].mean()
    for idx, day in enumerate(order_days):
        axes[0].scatter(idx, means[day], color="black", zorder=5, s=45, label="Mean" if idx == 0 else "")
        axes[0].text(idx, means[day] + 0.6, f"Mean: {means[day]:.1f}", ha="center", fontsize=9, fontweight="bold")
    axes[0].axhline(p75_delivery, color="#c53030", linestyle="--", linewidth=1.5, label=f"Delay Cutoff ({p75_delivery:.0f} min)")
    axes[0].set_title("Delivery Time by Day Type", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Day of the Week")
    axes[0].set_ylabel("Delivery Time (minutes)")
    axes[0].legend(loc="lower left")

    delay_by_day = (
        df.groupby("day_of_the_week", as_index=False)["is_delayed"]
        .mean()
        .assign(delay_pct=lambda d: d["is_delayed"] * 100.0)
    )
    sns.barplot(
        data=delay_by_day,
        x="day_of_the_week",
        y="delay_pct",
        order=order_days,
        hue="day_of_the_week",
        palette={"Weekday": "#dd6b20", "Weekend": "#3182ce"},
        legend=True,
        ax=axes[1],
    )
    for patch in axes[1].patches:
        h = patch.get_height()
        if h > 0:
            axes[1].text(patch.get_x() + patch.get_width() / 2, h + 1.0, f"{h:.1f}%", ha="center", fontsize=10, fontweight="bold")
    axes[1].set_ylim(0, 60)
    axes[1].set_title("Delayed Order Share by Day Type", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Day of the Week")
    axes[1].set_ylabel("Delayed Orders (%)")
    axes[1].legend(title="Day Type")
    fig.suptitle("FoodHub: Weekday vs Weekend Delivery Performance Association", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "fh_02_weekday_vs_weekend_delivery.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 3. Cuisine Order Volume and Delay Share
    cuisine_summary = (
        df.groupby("cuisine_type", as_index=False)
        .agg(orders=("order_id", "count"), delay_pct=("is_delayed", lambda s: 100.0 * s.mean()))
        .sort_values("orders", ascending=True)
    )
    fig, axes = plt.subplots(1, 2, figsize=(13, 6), sharey=True)
    axes[0].barh(cuisine_summary["cuisine_type"], cuisine_summary["orders"], color="#2b6cb0")
    axes[0].set_title("Order Volume by Cuisine", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Number of Orders")
    axes[0].set_ylabel("Cuisine Type")

    overall_delay = 100.0 * df["is_delayed"].mean()
    axes[1].barh(cuisine_summary["cuisine_type"], cuisine_summary["delay_pct"], color="#ed8936", label="Cuisine Delay %")
    axes[1].axvline(overall_delay, color="#c53030", linestyle="--", linewidth=1.5, label=f"Overall Delay ({overall_delay:.1f}%)")
    axes[1].set_title("Delay Share by Cuisine", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Delayed Orders (%)")
    axes[1].legend(loc="lower right")
    fig.suptitle("FoodHub: Cuisine Order Volume and Delay Share", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "fh_03_cuisine_order_volume_and_delay.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 4. Rating vs Delivery Time (rated orders only)
    rated_df = df.dropna(subset=["rating"]).copy()
    rated_df["rating_str"] = rated_df["rating"].astype(int).astype(str)
    fig, ax = plt.subplots(figsize=(8.5, 5))
    sns.boxplot(
        data=rated_df,
        x="rating_str",
        y="delivery_time",
        order=["3", "4", "5"],
        hue="rating_str",
        palette="Blues",
        legend=False,
        ax=ax,
    )
    ax.set_title(
        f"Rating vs Delivery Time (Spearman rho = {spearman_res.statistic:.3f}, p = {spearman_res.pvalue:.2f}, n = {len(rated_df)})",
        fontsize=12,
        fontweight="bold",
    )
    ax.set_xlabel("Customer Rating (1–5 scale; 'Not given' excluded)")
    ax.set_ylabel("Delivery Time (minutes)")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "fh_04_rating_vs_delivery_time.png", dpi=300)
    plt.close(fig)

    # 5. Top 10 Restaurants (Rule 6)
    plot_top10 = top10.sort_values(
        by=["avg_rating", "rated_orders", "restaurant_name"],
        ascending=[True, True, False],
    )
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    bars = ax.barh(plot_top10["restaurant_name"], plot_top10["avg_rating"], color="#38a169")
    for bar, (_, row) in zip(bars, plot_top10.iterrows()):
        ax.text(
            bar.get_width() + 0.03,
            bar.get_y() + bar.get_height() / 2,
            f"{row['avg_rating']:.3f} ({int(row['rated_orders'])} rated)",
            va="center",
            fontsize=9,
        )
    ax.set_xlim(0, 5.7)
    ax.set_title("Top 10 FoodHub Restaurants (>= 10 Rated Orders)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Average Rating")
    ax.set_ylabel("Restaurant Name")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "fh_05_top10_restaurants.png", dpi=300)
    plt.close(fig)


def run_eda() -> None:
    """Compute FoodHub summary statistics, associations, Top 10, and save charts."""
    df = pd.read_csv(CLEAN_PATH)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    p75_delivery = float(df["delivery_time"].quantile(0.75))

    # Weekday vs Weekend summary
    day_summary = (
        df.groupby("day_of_the_week", as_index=False)
        .agg(
            orders=("order_id", "count"),
            mean_delivery_time=("delivery_time", "mean"),
            median_delivery_time=("delivery_time", "median"),
            mean_prep_time=("food_preparation_time", "mean"),
            mean_cost=("cost_of_the_order", "mean"),
            delayed_orders=("is_delayed", "sum"),
            delay_share_pct=("is_delayed", lambda s: 100.0 * s.mean()),
        )
    )
    day_summary.to_csv(REPORTS_DIR / "foodhub_weekday_weekend_summary.csv", index=False)

    wkday_dt = df.loc[df["day_of_the_week"] == "Weekday", "delivery_time"]
    wkend_dt = df.loc[df["day_of_the_week"] == "Weekend", "delivery_time"]
    mw_u, mw_p = stats.mannwhitneyu(wkday_dt, wkend_dt, alternative="two-sided")
    ct = pd.crosstab(df["day_of_the_week"], df["is_delayed"])
    chi2, chi_p, _, _ = stats.chi2_contingency(ct)

    # Rating correlations (on non-missing ratings)
    rated_df = df.dropna(subset=["rating"]).copy()
    sp_rating_dt = stats.spearmanr(rated_df["rating"], rated_df["delivery_time"])
    sp_rating_prep = stats.spearmanr(rated_df["rating"], rated_df["food_preparation_time"])
    sp_rating_cost = stats.spearmanr(rated_df["rating"], rated_df["cost_of_the_order"])

    # Cuisine summary
    cuisine_summary = (
        df.groupby("cuisine_type", as_index=False)
        .agg(
            orders=("order_id", "count"),
            avg_cost=("cost_of_the_order", "mean"),
            avg_prep_time=("food_preparation_time", "mean"),
            avg_delivery_time=("delivery_time", "mean"),
            delay_share_pct=("is_delayed", lambda s: 100.0 * s.mean()),
            rated_orders=("rating", "count"),
            avg_rating=("rating", "mean"),
        )
        .sort_values("orders", ascending=False)
    )
    cuisine_summary.to_csv(REPORTS_DIR / "foodhub_cuisine_summary.csv", index=False)

    # Top 10 restaurants
    top10 = compute_top10_restaurants(df)
    top10.to_csv(REPORTS_DIR / "foodhub_top10_restaurants.csv", index=False)

    # Charts
    make_charts(df, p75_delivery, top10, sp_rating_dt)

    print("=== FOODHUB OVERALL KPIs ===")
    print(f"Total orders: {len(df)}")
    print(f"Unique customers: {df['customer_id'].nunique()}")
    print(f"Unique restaurants: {df['restaurant_name'].nunique()}")
    print(f"Unique cuisines: {df['cuisine_type'].nunique()}")
    print(f"Average delivery time: {df['delivery_time'].mean():.2f} min (p75 cutoff: {p75_delivery:.1f} min)")
    print(f"Delayed orders: {int(df['is_delayed'].sum())} ({100.0 * df['is_delayed'].mean():.2f}%)")
    print(f"Rated orders: {len(rated_df)}, Missing ratings: {int(df['rating'].isna().sum())}")
    print(f"Average rating (non-missing): {rated_df['rating'].mean():.2f}")

    print("\n=== WEEKDAY VS WEEKEND ASSOCIATION ===")
    print(day_summary.round(2).to_string(index=False))
    print(f"Mann-Whitney U (delivery_time): U = {mw_u:.1f}, p = {mw_p:.3e}")
    print(f"Chi-square (delay share): chi2 = {chi2:.2f}, p = {chi_p:.3e}")

    print("\n=== RATING ASSOCIATIONS (SPEARMAN, n = 1,162) ===")
    print(f"Rating vs Delivery Time:  rho = {sp_rating_dt.statistic:.4f}, p = {sp_rating_dt.pvalue:.4f}")
    print(f"Rating vs Prep Time:      rho = {sp_rating_prep.statistic:.4f}, p = {sp_rating_prep.pvalue:.4f}")
    print(f"Rating vs Order Cost:     rho = {sp_rating_cost.statistic:.4f}, p = {sp_rating_cost.pvalue:.4f}")

    print("\n=== TOP 10 RESTAURANTS (RULE 6) ===")
    print(top10.round(4).to_string(index=False))

    print("\n=== CHARTS SAVED ===")
    for p in sorted(CHARTS_DIR.glob("fh_*.png")):
        print(p)


if __name__ == "__main__":
    run_eda()
