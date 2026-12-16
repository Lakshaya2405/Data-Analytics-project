"""Delay-cause association analysis for the cleaned Kaggle food delivery dataset."""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

CLEAN_PATH = Path("data/processed/kaggle_cleaned.csv")
CHARTS_DIR = Path("charts")
REPORTS_DIR = Path("data/reports")

sns.set_theme(style="whitegrid", context="notebook")


def summarize_group(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Summarize order counts, mean/median delivery time, and delay share for a group."""
    sub = df.dropna(subset=[group_col]).copy()
    summary = (
        sub.groupby(group_col, as_index=False)
        .agg(
            orders=("ID", "count"),
            mean_time_min=("time_taken_min", "mean"),
            median_time_min=("time_taken_min", "median"),
            delayed_orders=("is_delayed", "sum"),
            delay_share_pct=("is_delayed", lambda s: 100.0 * s.mean()),
        )
        .sort_values("delay_share_pct", ascending=False)
    )
    return summary


def make_charts(
    df: pd.DataFrame,
    traffic_df: pd.DataFrame,
    weather_df: pd.DataFrame,
    daytype_df: pd.DataFrame,
    p75_time: float,
) -> None:
    """Create Kaggle delay-association charts with titles, labelled axes, and legends."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    overall_delay_pct = 100.0 * df["is_delayed"].mean()

    # 1. Traffic density vs delay share
    traffic_order = ["Low", "Medium", "High", "Jam"]
    t_plot = traffic_df.set_index("Road_traffic_density").reindex(traffic_order).reset_index()
    fig, ax = plt.subplots(figsize=(8.5, 5))
    bars = sns.barplot(
        data=t_plot,
        x="Road_traffic_density",
        y="delay_share_pct",
        hue="Road_traffic_density",
        palette={"Low": "#38a169", "Medium": "#d69e2e", "High": "#dd6b20", "Jam": "#c53030"},
        legend=False,
        ax=ax,
    )
    ax.axhline(
        overall_delay_pct,
        color="#2d3748",
        linestyle="--",
        linewidth=1.5,
        label=f"Overall Delay Share ({overall_delay_pct:.1f}%)",
    )
    for p in bars.patches:
        h = p.get_height()
        if h > 0:
            ax.text(p.get_x() + p.get_width() / 2, h + 1.0, f"{h:.1f}%", ha="center", fontweight="bold")
    ax.set_ylim(0, 52)
    ax.set_title("Kaggle: Delay Share Associated with Road Traffic Density", fontsize=13, fontweight="bold")
    ax.set_xlabel("Road Traffic Density")
    ax.set_ylabel("Delayed Orders (%)")
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "kg_01_traffic_delay_share.png", dpi=300)
    plt.close(fig)

    # 2. Weather conditions vs delay share
    w_plot = weather_df.sort_values("delay_share_pct", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(w_plot["weather_conditions"], w_plot["delay_share_pct"], color="#3182ce", label="Weather Delay %")
    ax.axvline(
        overall_delay_pct,
        color="#c53030",
        linestyle="--",
        linewidth=1.5,
        label=f"Overall Delay Share ({overall_delay_pct:.1f}%)",
    )
    for idx, (_, row) in enumerate(w_plot.iterrows()):
        ax.text(row["delay_share_pct"] + 0.5, idx, f"{row['delay_share_pct']:.1f}%", va="center", fontsize=9)
    ax.set_xlim(0, max(w_plot["delay_share_pct"].max() + 6, 35))
    ax.set_title("Kaggle: Delay Share Associated with Weather Conditions", fontsize=13, fontweight="bold")
    ax.set_xlabel("Delayed Orders (%)")
    ax.set_ylabel("Weather Conditions")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "kg_02_weather_delay_share.png", dpi=300)
    plt.close(fig)

    # 3. Weekday vs Weekend in Kaggle (no weekday difference)
    fig, ax = plt.subplots(figsize=(7.5, 5))
    d_plot = daytype_df.set_index("day_type").reindex(["Weekday", "Weekend"]).reset_index()
    bars = sns.barplot(
        data=d_plot,
        x="day_type",
        y="delay_share_pct",
        hue="day_type",
        palette={"Weekday": "#718096", "Weekend": "#4a5568"},
        legend=True,
        ax=ax,
    )
    ax.axhline(
        overall_delay_pct,
        color="#c53030",
        linestyle="--",
        linewidth=1.5,
        label=f"Overall Delay Share ({overall_delay_pct:.1f}%)",
    )
    for p in bars.patches:
        h = p.get_height()
        if h > 0:
            ax.text(p.get_x() + p.get_width() / 2, h + 0.8, f"{h:.1f}%", ha="center", fontweight="bold")
    ax.set_ylim(0, 42)
    ax.set_title(
        f"Kaggle: Weekday vs Weekend Delay Share\n(Both 24.7% — No Weekday Effect; p75 = {p75_time:.0f} min)",
        fontsize=11.5,
        fontweight="bold",
    )
    ax.set_xlabel("Day Type")
    ax.set_ylabel("Delayed Orders (%)")
    ax.legend(title="Reference / Group", loc="upper right")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "kg_03_weekday_vs_weekend_no_effect.png", dpi=300)
    plt.close(fig)

    # 4. Multiple deliveries & distance bins
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
    multi_df = summarize_group(df, "multiple_deliveries").sort_values("multiple_deliveries")
    multi_df["multi_label"] = multi_df["multiple_deliveries"].astype(int).astype(str)
    sns.barplot(
        data=multi_df,
        x="multi_label",
        y="delay_share_pct",
        hue="multi_label",
        palette="OrRd",
        legend=False,
        ax=axes[0],
    )
    for p in axes[0].patches:
        h = p.get_height()
        if h > 0:
            axes[0].text(p.get_x() + p.get_width() / 2, h + 1.2, f"{h:.1f}%", ha="center", fontsize=9, fontweight="bold")
    axes[0].set_ylim(0, 100)
    axes[0].set_title("Delay Share by Multiple Deliveries", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Number of Simultaneous Deliveries")
    axes[0].set_ylabel("Delayed Orders (%)")

    dist_valid = df.dropna(subset=["distance_km"]).copy()
    dist_valid["distance_bin"] = pd.cut(
        dist_valid["distance_km"],
        bins=[0, 5, 10, 15, 25],
        labels=["0-5 km", "5-10 km", "10-15 km", "15-25 km"],
    )
    dist_summary = (
        dist_valid.groupby("distance_bin", observed=False, as_index=False)["is_delayed"]
        .mean()
        .assign(delay_pct=lambda d: 100.0 * d["is_delayed"])
    )
    sns.barplot(
        data=dist_summary,
        x="distance_bin",
        y="delay_pct",
        hue="distance_bin",
        palette="Blues",
        legend=False,
        ax=axes[1],
    )
    for p in axes[1].patches:
        h = p.get_height()
        if h > 0:
            axes[1].text(p.get_x() + p.get_width() / 2, h + 1.0, f"{h:.1f}%", ha="center", fontsize=9, fontweight="bold")
    axes[1].set_ylim(0, 55)
    axes[1].set_title("Delay Share by Delivery Distance (India Coords Only)", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Haversine Distance Band")
    axes[1].set_ylabel("Delayed Orders (%)")

    fig.suptitle("Kaggle: Operational & Distance Factors Associated with Delays", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "kg_04_distance_and_multi_deliveries.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def run_analysis() -> None:
    """Compute Kaggle delay-factor associations, statistical tests, and charts."""
    df = pd.read_csv(CLEAN_PATH)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    p75_time = float(df["time_taken_min"].quantile(0.75))

    traffic_df = summarize_group(df, "Road_traffic_density")
    weather_df = summarize_group(df, "weather_conditions")
    daytype_df = summarize_group(df, "day_type")
    multi_df = summarize_group(df, "multiple_deliveries")
    vehicle_cond_df = summarize_group(df, "Vehicle_condition")
    festival_df = summarize_group(df, "Festival")
    city_df = summarize_group(df, "City")

    traffic_df.to_csv(REPORTS_DIR / "kaggle_traffic_summary.csv", index=False)
    weather_df.to_csv(REPORTS_DIR / "kaggle_weather_summary.csv", index=False)
    daytype_df.to_csv(REPORTS_DIR / "kaggle_daytype_summary.csv", index=False)

    # Statistical tests (association checks)
    chi_traffic = stats.chi2_contingency(pd.crosstab(df["Road_traffic_density"], df["is_delayed"]))
    chi_weather = stats.chi2_contingency(pd.crosstab(df["weather_conditions"], df["is_delayed"]))
    chi_daytype = stats.chi2_contingency(pd.crosstab(df["day_type"], df["is_delayed"]))

    corr_rows = []
    for col in ["distance_km", "Delivery_person_Age", "Delivery_person_Ratings", "multiple_deliveries", "Vehicle_condition"]:
        sub = df[[col, "time_taken_min"]].dropna()
        rho, pval = stats.spearmanr(sub[col], sub["time_taken_min"])
        corr_rows.append(
            {
                "variable": col,
                "n_valid": len(sub),
                "spearman_rho": round(float(rho), 4),
                "p_value": float(pval),
            }
        )
    corr_df = pd.DataFrame(corr_rows)
    corr_df.to_csv(REPORTS_DIR / "kaggle_factor_correlations.csv", index=False)

    make_charts(df, traffic_df, weather_df, daytype_df, p75_time)

    print("=== KAGGLE OVERALL DELAY SUMMARY ===")
    print(f"Total orders: {len(df)}")
    print(f"75th percentile cutoff: {p75_time:.1f} min")
    print(f"Delayed orders (> {p75_time:.1f} min): {int(df['is_delayed'].sum())} ({100.0 * df['is_delayed'].mean():.2f}%)")

    print("\n=== TRAFFIC DENSITY ASSOCIATION ===")
    print(traffic_df.round(2).to_string(index=False))
    print(f"Chi-square (traffic vs delay): chi2 = {chi_traffic.statistic:.2f}, p = {chi_traffic.pvalue:.3e}")

    print("\n=== WEATHER CONDITIONS ASSOCIATION ===")
    print(weather_df.round(2).to_string(index=False))
    print(f"Chi-square (weather vs delay): chi2 = {chi_weather.statistic:.2f}, p = {chi_weather.pvalue:.3e}")

    print("\n=== WEEKDAY VS WEEKEND (NO WEEKDAY EFFECT) ===")
    print(daytype_df.round(2).to_string(index=False))
    print(f"Chi-square (day_type vs delay): chi2 = {chi_daytype.statistic:.4f}, p = {chi_daytype.pvalue:.4f}")

    print("\n=== ADDITIONAL ASSOCIATIONS ===")
    print("Multiple deliveries:")
    print(multi_df.round(2).to_string(index=False))
    print("\nFestival:")
    print(festival_df.round(2).to_string(index=False))
    print("\nVehicle condition:")
    print(vehicle_cond_df.round(2).to_string(index=False))
    print("\nCity:")
    print(city_df.round(2).to_string(index=False))

    print("\n=== NUMERIC SPEARMAN CORRELATIONS WITH time_taken_min ===")
    print(corr_df.to_string(index=False))

    print("\n=== CHARTS SAVED ===")
    for p in sorted(CHARTS_DIR.glob("kg_*.png")):
        print(p)


if __name__ == "__main__":
    run_analysis()
