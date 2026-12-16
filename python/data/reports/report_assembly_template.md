# Report Assembly Map — HCL Academic Program, Project No. 19
**Title:** Food Delivery Performance and Restaurant Intelligence System  
*(Structured map of sections, tables, figures, and placeholders—add your own prose where marked.)*

---

## Front Matter
- **Title Page:** Project No. 19 — Food Delivery Performance and Restaurant Intelligence System
- **Acknowledgement:** `[USER TO WRITE]`

---

## Executive Summary / KPI Snapshot
- **Figure 0 (Power BI KPI Cards):** Screenshot of the 7 verified KPI cards:
  - Total Orders: `1,898` | Restaurants: `178` | Avg Delivery Time: `24.16` min | Avg Rating: `4.34` | Ratings Missing: `736` | Delayed Orders: `430` | Delay Share: `22.7%`
- **Table 1 — Dataset Scope (Kept Separate, Never Merged):**
  - FoodHub (`data/raw/food_order.csv`): `1,898` rows × `9` columns (Primary performance, rating & restaurant intelligence)
  - Kaggle (`data/raw/kaggle_train.csv`): `45,593` rows × `20` columns (Delay-factor association analysis only)

---

## 1. Introduction
- `[USER TO WRITE: problem context and objectives]`

## 2. Literature Review
- `[USER TO WRITE]`

---

## 3. Data Profiling, Cleaning & Rule Verification
- **Table 2 — FoodHub Cleaning Audit Log:** `data/reports/foodhub_cleaning_log.csv` (`FH-R01` 3 trimmed restaurant names; `FH-R04` 736 `"Not given"` -> `NaN`; `FH-R06` 430 delayed at `p75 = 28.0` min; `1,898` rows out)
- **Table 3 — Planted Test Rows & Verification Log (Separate Copy):** `data/reports/test_planted_rows.csv` & `data/reports/test_foodhub_cleaning_log.csv` (`1` exact duplicate removed, `2` repeated-ID rows flagged, `1` extreme 150-min delivery flagged)
- **Table 4 — Kaggle Cleaning Audit Log:** `data/reports/kaggle_cleaning_log.csv` (removed `"(min) "` and `"conditions "`, standardized `"NaN"`, `53` ratings `> 5` set to `NaN`, `4,071` out-of-India distances set to `NaN`, `11,269` delayed at `p75 = 32.0` min)
- **Figure 1 — Power BI Data Quality Page:** Screenshot showing DQ log and `0` duplicates / `0` over-60-min orders / `736` missing ratings

---

## 4. FoodHub Exploratory Data Analysis (Associations Only)
- **Figure 2 — Delivery Time Distribution & Delay Cutoff:** `charts/fh_01_delivery_time_distribution.png` (`min = 15`, `median = 25.0`, `p75 = 28.0`, `max = 33`)
- **Table 5 & Figure 3 — Weekday vs Weekend Association:**
  - Table: `data/reports/foodhub_weekday_weekend_summary.csv`
  - Figure: `charts/fh_02_weekday_vs_weekend_delivery.png`
  - Key metrics: Weekday mean `28.34` min (`48.1%` delayed) vs Weekend mean `22.47` min (`12.4%` delayed); Mann-Whitney `p = 6.70e-119`, Chi-square `p = 3.61e-63`
- **Table 6 & Figure 4 — Cuisine Order Volume & Delay Share:**
  - Table: `data/reports/foodhub_cuisine_summary.csv`
  - Figure: `charts/fh_03_cuisine_order_volume_and_delay.png`
- **Figure 5 — Rating vs Delivery Time:**
  - Figure: `charts/fh_04_rating_vs_delivery_time.png`
  - Key metrics: Spearman `rho = 0.001` (`0.0007`), `p = 0.98` (`0.9809`) across `n = 1,162` rated orders (no statistically significant monotonic association)
- **Table 7 & Figure 6 — Top 10 Restaurants (Rule 6):**
  - Table: `data/reports/foodhub_top10_restaurants.csv` (`>= 10` rated orders; ranked by `avg_rating` DESC, `rated_orders` DESC, `restaurant_name` A–Z)
  - Figure: `charts/fh_05_top10_restaurants.png`

---

## 5. Kaggle Delay-Cause Association Analysis (Associations Only)
- **Table 8 & Figure 7 — Road Traffic Density Association:**
  - Table: `data/reports/kaggle_traffic_summary.csv`
  - Figure: `charts/kg_01_traffic_delay_share.png`
  - Key metrics: `Low` `6.4%` delayed vs `Jam` `44.0%` delayed (`11,269` delayed overall at `p75 = 32.0` min; Chi-square `p < 0.001`)
- **Table 9 & Figure 8 — Weather Conditions Association:**
  - Table: `data/reports/kaggle_weather_summary.csv`
  - Figure: `charts/kg_02_weather_delay_share.png` (`Fog 38.1%`, `Cloudy 37.5%` vs `Sunny 10.2%`)
- **Table 10 & Figure 9 — Weekday vs Weekend Check (No Weekday Effect):**
  - Table: `data/reports/kaggle_daytype_summary.csv`
  - Figure: `charts/kg_03_weekday_vs_weekend_no_effect.png`
  - Key metrics: Weekday `24.7%` vs Weekend `24.7%`, Chi-square `p = 0.967` (do not claim a weekday effect)
- **Table 11 & Figure 10 — Distance & Multiple Deliveries:**
  - Table: `data/reports/kaggle_factor_correlations.csv`
  - Figure: `charts/kg_04_distance_and_multi_deliveries.png` (`distance_km` `rho = 0.3201`, `multiple_deliveries` `rho = 0.3393`)

---

## 6. Manual Verification & Oracle SQL Validation
- **Table 12 — Manual Delivery-Time Audit (5 Restaurants):** `data/reports/manual_check_5_restaurants.csv`
  - Momoya: `30` orders, sum `754`, avg `25.1333`
  - Rubirosa: `37` orders, sum `876`, avg `23.6757`
  - Blue Ribbon Sushi Bar & Grill: `44` orders, sum `1030`, avg `23.4091`
  - Han Dynasty: `46` orders, sum `1065`, avg `23.1522`
  - TAO: `49` orders, sum `1135`, avg `23.1633`
- **Table 13 — Oracle SQL Validation Part A & Q1–Q12:**
  - Scripts: `sql/01_schema.sql` through `sql/06_validation_part_a.sql`
  - Output placeholder: `[PASTE YOUR ORACLE SQL 10-OF-10 PASS OUTPUT AND QUERY TABLES HERE]`

---

## 7. Power BI Dashboard
- **Figure 11 — Executive Overview KPI Cards** (screenshot)
- **Figure 12 — Restaurant Performance Page** (screenshot)
- **Figure 13 — Delay Analysis Page** (screenshot)
- **Figure 14 — Data Quality Page** (screenshot)

---

## 8. Limitations, Reflection & Conclusion
- **Methodological Note:** All findings describe statistical associations observed in each separate dataset, not proven causal effects.
- **Reflection:** `[USER TO WRITE]`
