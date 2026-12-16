-- ============================================================================
-- Phase 8 (P8) - Step 3: Final Load (Transform Staging -> Dim, Fact, Audit Log)
-- ============================================================================

DELETE FROM fact_foodhub_orders;
DELETE FROM dim_restaurants;
DELETE FROM cleaning_audit_log;

-- 1. Load Dimension Table: dim_restaurants (178 distinct trimmed restaurants)
INSERT INTO dim_restaurants (restaurant_name, primary_cuisine)
SELECT
    TRIM(restaurant_name) AS restaurant_name,
    STATS_MODE(TRIM(cuisine_type)) AS primary_cuisine
FROM stg_foodhub_orders
GROUP BY TRIM(restaurant_name)
ORDER BY TRIM(restaurant_name);

-- 2. Load Fact Table: fact_foodhub_orders
-- Computes 75th percentile dynamically via PERCENTILE_CONT(0.75) (never hardcoded)
-- Converts 'Not given' ratings to NULL (never 0)
INSERT INTO fact_foodhub_orders (
    order_id,
    customer_id,
    restaurant_id,
    restaurant_name,
    cuisine_type,
    cost_of_the_order,
    day_of_the_week,
    rating,
    flag_rating_missing,
    food_preparation_time,
    delivery_time,
    total_time_minutes,
    is_delayed
)
WITH p75_calc AS (
    SELECT PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY delivery_time) AS p75_delivery
    FROM stg_foodhub_orders
)
SELECT
    s.order_id,
    s.customer_id,
    r.restaurant_id,
    TRIM(s.restaurant_name) AS restaurant_name,
    TRIM(s.cuisine_type) AS cuisine_type,
    s.cost_of_the_order,
    TRIM(s.day_of_the_week) AS day_of_the_week,
    CASE
        WHEN TRIM(s.rating) = 'Not given' THEN NULL
        ELSE TO_NUMBER(TRIM(s.rating))
    END AS rating,
    CASE
        WHEN TRIM(s.rating) = 'Not given' THEN 1
        ELSE 0
    END AS flag_rating_missing,
    s.food_preparation_time,
    s.delivery_time,
    (s.food_preparation_time + s.delivery_time) AS total_time_minutes,
    CASE
        WHEN s.delivery_time > p.p75_delivery THEN 1
        ELSE 0
    END AS is_delayed
FROM stg_foodhub_orders s
JOIN dim_restaurants r
  ON TRIM(s.restaurant_name) = r.restaurant_name
CROSS JOIN p75_calc p;

-- 3. Log cleaning rules (Rule 3: Rule ID + Row Count)
INSERT INTO cleaning_audit_log (rule_id, action, rows_affected, description)
SELECT 'FH-SQL-R01', 'standardized_text',
       COUNT(*),
       'Trimmed leading/trailing spaces on restaurant_name during load.'
FROM stg_foodhub_orders
WHERE restaurant_name <> TRIM(restaurant_name);

INSERT INTO cleaning_audit_log (rule_id, action, rows_affected, description)
SELECT 'FH-SQL-R02', 'converted_rating_to_null',
       COUNT(*),
       'Converted "Not given" ratings to NULL (never 0) and set flag_rating_missing = 1.'
FROM fact_foodhub_orders
WHERE rating IS NULL;

INSERT INTO cleaning_audit_log (rule_id, action, rows_affected, description)
SELECT 'FH-SQL-R03', 'derived_delay_flag',
       SUM(is_delayed),
       'Flagged delayed orders where delivery_time > PERCENTILE_CONT(0.75).'
FROM fact_foodhub_orders;

COMMIT;

SELECT * FROM cleaning_audit_log ORDER BY rule_id;
