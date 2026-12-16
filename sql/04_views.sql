-- ============================================================================
-- Phase 8 (P8) - Step 4: Analytical Views
-- ============================================================================

CREATE OR REPLACE VIEW vw_foodhub_kpis AS
SELECT
    COUNT(*)                                                AS total_orders,
    COUNT(DISTINCT restaurant_id)                           AS unique_restaurants,
    COUNT(DISTINCT customer_id)                             AS unique_customers,
    ROUND(AVG(delivery_time), 2)                            AS avg_delivery_time,
    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY delivery_time) AS p75_delivery_cutoff,
    ROUND(AVG(food_preparation_time), 2)                    AS avg_prep_time,
    ROUND(AVG(cost_of_the_order), 2)                        AS avg_order_cost,
    ROUND(AVG(rating), 2)                                   AS avg_rating,
    SUM(flag_rating_missing)                                AS ratings_missing,
    SUM(is_delayed)                                         AS delayed_orders,
    ROUND(100 * AVG(is_delayed), 1)                         AS delay_share_pct
FROM fact_foodhub_orders;

CREATE OR REPLACE VIEW vw_restaurant_performance AS
SELECT
    r.restaurant_id,
    r.restaurant_name,
    r.primary_cuisine,
    COUNT(f.order_id)                                       AS total_orders,
    COUNT(f.rating)                                         AS rated_orders,
    SUM(f.flag_rating_missing)                              AS missing_ratings,
    ROUND(AVG(f.rating), 4)                                 AS avg_rating,
    ROUND(AVG(f.cost_of_the_order), 2)                      AS avg_cost,
    ROUND(AVG(f.food_preparation_time), 2)                  AS avg_prep_time,
    ROUND(AVG(f.delivery_time), 4)                          AS avg_delivery_time,
    SUM(f.is_delayed)                                       AS delayed_orders,
    ROUND(100 * AVG(f.is_delayed), 2)                       AS delay_share_pct
FROM dim_restaurants r
JOIN fact_foodhub_orders f
  ON r.restaurant_id = f.restaurant_id
GROUP BY r.restaurant_id, r.restaurant_name, r.primary_cuisine;

-- Rule 6: >= 10 rated orders, ranked by avg_rating DESC, rated_orders DESC, name A-Z
CREATE OR REPLACE VIEW vw_top10_restaurants AS
SELECT
    ROW_NUMBER() OVER (
        ORDER BY avg_rating DESC, rated_orders DESC, restaurant_name ASC
    ) AS rank_num,
    restaurant_name,
    primary_cuisine,
    total_orders,
    rated_orders,
    avg_rating,
    avg_delivery_time,
    delay_share_pct
FROM vw_restaurant_performance
WHERE rated_orders >= 10
ORDER BY avg_rating DESC, rated_orders DESC, restaurant_name ASC
FETCH FIRST 10 ROWS ONLY;

CREATE OR REPLACE VIEW vw_daytype_performance AS
SELECT
    day_of_the_week,
    COUNT(*)                                                AS total_orders,
    ROUND(AVG(delivery_time), 2)                            AS avg_delivery_time,
    MEDIAN(delivery_time)                                   AS median_delivery_time,
    ROUND(AVG(food_preparation_time), 2)                    AS avg_prep_time,
    ROUND(AVG(cost_of_the_order), 2)                        AS avg_cost,
    SUM(is_delayed)                                         AS delayed_orders,
    ROUND(100 * AVG(is_delayed), 1)                         AS delay_share_pct
FROM fact_foodhub_orders
GROUP BY day_of_the_week;

CREATE OR REPLACE VIEW vw_cuisine_performance AS
SELECT
    cuisine_type,
    COUNT(*)                                                AS total_orders,
    ROUND(SUM(cost_of_the_order), 2)                        AS total_revenue,
    ROUND(AVG(cost_of_the_order), 2)                        AS avg_cost,
    ROUND(AVG(food_preparation_time), 2)                    AS avg_prep_time,
    ROUND(AVG(delivery_time), 2)                            AS avg_delivery_time,
    ROUND(AVG(total_time_minutes), 2)                       AS avg_total_time,
    COUNT(rating)                                           AS rated_orders,
    ROUND(AVG(rating), 2)                                   AS avg_rating,
    SUM(is_delayed)                                         AS delayed_orders,
    ROUND(100 * AVG(is_delayed), 1)                         AS delay_share_pct
FROM fact_foodhub_orders
GROUP BY cuisine_type;
