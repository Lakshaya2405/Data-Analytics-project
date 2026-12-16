-- ============================================================================
-- Phase 8 (P8) - Step 5: Analytical Queries Q1 to Q12 (including Q8b and Q10c)
-- ============================================================================

-- Q1: Overall Executive KPIs
SELECT * FROM vw_foodhub_kpis;

-- Q2: Order Volume & Share by Day of the Week
SELECT
    day_of_the_week,
    COUNT(*) AS total_orders,
    ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS order_share_pct
FROM fact_foodhub_orders
GROUP BY day_of_the_week
ORDER BY total_orders DESC;

-- Q3: Weekday vs Weekend Delivery Performance & Delay Share Association
SELECT
    day_of_the_week,
    total_orders,
    avg_delivery_time,
    median_delivery_time,
    delayed_orders,
    delay_share_pct
FROM vw_daytype_performance
ORDER BY delay_share_pct DESC;

-- Q4: Top 10 Cuisines by Order Volume and Revenue
SELECT
    cuisine_type,
    total_orders,
    total_revenue,
    avg_cost,
    avg_delivery_time,
    delay_share_pct
FROM vw_cuisine_performance
ORDER BY total_orders DESC
FETCH FIRST 10 ROWS ONLY;

-- Q5: Cuisine Preparation Time, Delivery Time, and Total Time Breakdown
SELECT
    cuisine_type,
    total_orders,
    avg_prep_time,
    avg_delivery_time,
    avg_total_time,
    avg_rating
FROM vw_cuisine_performance
ORDER BY avg_total_time DESC;

-- Q6: Rating Distribution (Including Missing 'Not given' Converted to NULL)
SELECT
    NVL(TO_CHAR(rating), 'Not given (NULL)') AS rating_bucket,
    COUNT(*) AS order_count,
    ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct
FROM fact_foodhub_orders
GROUP BY rating
ORDER BY rating NULLS LAST;

-- Q7: Delivery Time and Prep Time Across Rating Levels
SELECT
    NVL(TO_CHAR(rating), 'Not given (NULL)') AS rating_bucket,
    COUNT(*) AS orders,
    ROUND(AVG(delivery_time), 2) AS avg_delivery_time,
    MEDIAN(delivery_time) AS median_delivery_time,
    ROUND(AVG(food_preparation_time), 2) AS avg_prep_time,
    ROUND(100 * AVG(is_delayed), 2) AS delay_share_pct
FROM fact_foodhub_orders
GROUP BY rating
ORDER BY rating NULLS LAST;

-- Q8: Top 10 Restaurants (Rule 6: >=10 rated orders, avg_rating DESC, rated_orders DESC, name A-Z)
SELECT * FROM vw_top10_restaurants;

-- Q8b: Top 10 Restaurants by Total Order Volume
SELECT
    restaurant_name,
    primary_cuisine,
    total_orders,
    rated_orders,
    avg_rating,
    ROUND(avg_delivery_time, 2) AS avg_delivery_time,
    delay_share_pct
FROM vw_restaurant_performance
ORDER BY total_orders DESC, restaurant_name ASC
FETCH FIRST 10 ROWS ONLY;

-- Q9: High-Delay Restaurants (>= 10 total orders, sorted by delay share DESC)
SELECT
    restaurant_name,
    primary_cuisine,
    total_orders,
    delayed_orders,
    delay_share_pct,
    ROUND(avg_delivery_time, 2) AS avg_delivery_time
FROM vw_restaurant_performance
WHERE total_orders >= 10
ORDER BY delay_share_pct DESC, avg_delivery_time DESC, restaurant_name ASC
FETCH FIRST 10 ROWS ONLY;

-- Q10: Order Cost Tiers vs Delivery Performance
SELECT
    CASE
        WHEN cost_of_the_order < 15 THEN 'Low (< $15)'
        WHEN cost_of_the_order <= 25 THEN 'Medium ($15-$25)'
        ELSE 'High (> $25)'
    END AS cost_tier,
    COUNT(*) AS total_orders,
    ROUND(AVG(cost_of_the_order), 2) AS avg_cost,
    ROUND(AVG(delivery_time), 2) AS avg_delivery_time,
    ROUND(AVG(rating), 2) AS avg_rating,
    ROUND(100 * AVG(is_delayed), 2) AS delay_share_pct
FROM fact_foodhub_orders
GROUP BY
    CASE
        WHEN cost_of_the_order < 15 THEN 'Low (< $15)'
        WHEN cost_of_the_order <= 25 THEN 'Medium ($15-$25)'
        ELSE 'High (> $25)'
    END
ORDER BY avg_cost;

-- Q10c: Cuisine x Day-of-Week Delay Share Cross-Tabulation
SELECT
    cuisine_type,
    COUNT(CASE WHEN day_of_the_week = 'Weekday' THEN 1 END) AS weekday_orders,
    ROUND(100 * AVG(CASE WHEN day_of_the_week = 'Weekday' THEN is_delayed END), 1) AS weekday_delay_pct,
    COUNT(CASE WHEN day_of_the_week = 'Weekend' THEN 1 END) AS weekend_orders,
    ROUND(100 * AVG(CASE WHEN day_of_the_week = 'Weekend' THEN is_delayed END), 1) AS weekend_delay_pct
FROM fact_foodhub_orders
GROUP BY cuisine_type
ORDER BY COUNT(*) DESC;

-- Q11: Top 10 Repeat Customers by Order Count and Total Spend
SELECT
    customer_id,
    COUNT(*) AS total_orders,
    ROUND(SUM(cost_of_the_order), 2) AS total_spend,
    ROUND(AVG(cost_of_the_order), 2) AS avg_order_cost,
    ROUND(AVG(delivery_time), 2) AS avg_delivery_time
FROM fact_foodhub_orders
GROUP BY customer_id
ORDER BY total_orders DESC, total_spend DESC, customer_id ASC
FETCH FIRST 10 ROWS ONLY;

-- Q12: Manual Audit Check for Five Restaurants (counts, sums, averages)
SELECT
    restaurant_name,
    COUNT(*) AS orders,
    SUM(delivery_time) AS delivery_time_sum,
    ROUND(AVG(delivery_time), 4) AS avg_delivery_time
FROM fact_foodhub_orders
WHERE restaurant_name IN (
    'Momoya',
    'Rubirosa',
    'Blue Ribbon Sushi Bar & Grill',
    'Han Dynasty',
    'TAO'
)
GROUP BY restaurant_name
ORDER BY orders ASC;
