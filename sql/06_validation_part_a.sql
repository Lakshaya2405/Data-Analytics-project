-- ============================================================================
-- Phase 8 (P8) - Step 6: Validation Part A (10 Automated Checks)
-- Expected: 10 of 10 checks PASS
-- ============================================================================

WITH validation_checks AS (
    SELECT 'CHK-01' AS check_id,
           'Staging row count' AS check_name,
           TO_CHAR(COUNT(*)) AS observed_value,
           '1898' AS expected_value,
           CASE WHEN COUNT(*) = 1898 THEN 'PASS' ELSE 'FAIL' END AS status
    FROM stg_foodhub_orders

    UNION ALL
    SELECT 'CHK-02',
           'Final fact row count',
           TO_CHAR(COUNT(*)),
           '1898',
           CASE WHEN COUNT(*) = 1898 THEN 'PASS' ELSE 'FAIL' END
    FROM fact_foodhub_orders

    UNION ALL
    SELECT 'CHK-03',
           'Distinct order_id count (no duplicates)',
           TO_CHAR(COUNT(DISTINCT order_id)),
           '1898',
           CASE WHEN COUNT(DISTINCT order_id) = 1898 THEN 'PASS' ELSE 'FAIL' END
    FROM fact_foodhub_orders

    UNION ALL
    SELECT 'CHK-04',
           'Distinct restaurant count',
           TO_CHAR(COUNT(DISTINCT restaurant_id)),
           '178',
           CASE WHEN COUNT(DISTINCT restaurant_id) = 178 THEN 'PASS' ELSE 'FAIL' END
    FROM fact_foodhub_orders

    UNION ALL
    SELECT 'CHK-05',
           'Untrimmed restaurant_name count',
           TO_CHAR(COUNT(*)),
           '0',
           CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END
    FROM fact_foodhub_orders
    WHERE restaurant_name <> TRIM(restaurant_name)

    UNION ALL
    SELECT 'CHK-06',
           'Missing ratings = 736 and zero ratings = 0',
           'missing=' || SUM(CASE WHEN rating IS NULL THEN 1 ELSE 0 END)
           || ', zero=' || SUM(CASE WHEN rating = 0 THEN 1 ELSE 0 END),
           'missing=736, zero=0',
           CASE
               WHEN SUM(CASE WHEN rating IS NULL THEN 1 ELSE 0 END) = 736
                AND SUM(CASE WHEN rating = 0 THEN 1 ELSE 0 END) = 0
               THEN 'PASS' ELSE 'FAIL'
           END
    FROM fact_foodhub_orders

    UNION ALL
    SELECT 'CHK-07',
           'Dynamic p75 = 28 min and delayed_orders = 430',
           'p75=' || PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY delivery_time)
           || ', delayed=' || SUM(is_delayed),
           'p75=28, delayed=430',
           CASE
               WHEN PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY delivery_time) = 28
                AND SUM(is_delayed) = 430
               THEN 'PASS' ELSE 'FAIL'
           END
    FROM fact_foodhub_orders

    UNION ALL
    SELECT 'CHK-08',
           'Weekday (263/547) & Weekend (167/1351) delayed counts',
           'wkday=' || SUM(CASE WHEN day_of_the_week = 'Weekday' AND is_delayed = 1 THEN 1 ELSE 0 END)
           || '/' || SUM(CASE WHEN day_of_the_week = 'Weekday' THEN 1 ELSE 0 END)
           || ', wkend=' || SUM(CASE WHEN day_of_the_week = 'Weekend' AND is_delayed = 1 THEN 1 ELSE 0 END)
           || '/' || SUM(CASE WHEN day_of_the_week = 'Weekend' THEN 1 ELSE 0 END),
           'wkday=263/547, wkend=167/1351',
           CASE
               WHEN SUM(CASE WHEN day_of_the_week = 'Weekday' AND is_delayed = 1 THEN 1 ELSE 0 END) = 263
                AND SUM(CASE WHEN day_of_the_week = 'Weekday' THEN 1 ELSE 0 END) = 547
                AND SUM(CASE WHEN day_of_the_week = 'Weekend' AND is_delayed = 1 THEN 1 ELSE 0 END) = 167
                AND SUM(CASE WHEN day_of_the_week = 'Weekend' THEN 1 ELSE 0 END) = 1351
               THEN 'PASS' ELSE 'FAIL'
           END
    FROM fact_foodhub_orders

    UNION ALL
    SELECT 'CHK-09',
           'Overall avg delivery = 24.16 and avg rating = 4.34',
           'avg_dt=' || TO_CHAR(ROUND(AVG(delivery_time), 2), 'FM90.00')
           || ', avg_rating=' || TO_CHAR(ROUND(AVG(rating), 2), 'FM90.00'),
           'avg_dt=24.16, avg_rating=4.34',
           CASE
               WHEN ROUND(AVG(delivery_time), 2) = 24.16
                AND ROUND(AVG(rating), 2) = 4.34
               THEN 'PASS' ELSE 'FAIL'
           END
    FROM fact_foodhub_orders

    UNION ALL
    SELECT 'CHK-10',
           'Manual audit sums for 5 restaurants match',
           'M=' || SUM(CASE WHEN restaurant_name = 'Momoya' THEN delivery_time ELSE 0 END)
           || ', R=' || SUM(CASE WHEN restaurant_name = 'Rubirosa' THEN delivery_time ELSE 0 END)
           || ', B=' || SUM(CASE WHEN restaurant_name = 'Blue Ribbon Sushi Bar & Grill' THEN delivery_time ELSE 0 END)
           || ', H=' || SUM(CASE WHEN restaurant_name = 'Han Dynasty' THEN delivery_time ELSE 0 END)
           || ', T=' || SUM(CASE WHEN restaurant_name = 'TAO' THEN delivery_time ELSE 0 END),
           'M=754, R=876, B=1030, H=1065, T=1135',
           CASE
               WHEN SUM(CASE WHEN restaurant_name = 'Momoya' THEN delivery_time ELSE 0 END) = 754
                AND SUM(CASE WHEN restaurant_name = 'Rubirosa' THEN delivery_time ELSE 0 END) = 876
                AND SUM(CASE WHEN restaurant_name = 'Blue Ribbon Sushi Bar & Grill' THEN delivery_time ELSE 0 END) = 1030
                AND SUM(CASE WHEN restaurant_name = 'Han Dynasty' THEN delivery_time ELSE 0 END) = 1065
                AND SUM(CASE WHEN restaurant_name = 'TAO' THEN delivery_time ELSE 0 END) = 1135
               THEN 'PASS' ELSE 'FAIL'
           END
    FROM fact_foodhub_orders
)
SELECT check_id, check_name, observed_value, expected_value, status
FROM validation_checks
UNION ALL
SELECT 'SUMMARY',
       'Total checks passed',
       TO_CHAR(SUM(CASE WHEN status = 'PASS' THEN 1 ELSE 0 END)) || ' of ' || TO_CHAR(COUNT(*)),
       '10 of 10',
       CASE WHEN SUM(CASE WHEN status = 'PASS' THEN 1 ELSE 0 END) = COUNT(*) THEN 'PASS' ELSE 'FAIL' END
FROM validation_checks;
