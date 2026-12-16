-- ============================================================================
-- Phase 8 (P8) - Step 1: Oracle SQL Schema (Staging, Final Tables, Audit Log)
-- Project: Food Delivery Performance and Restaurant Intelligence System
-- ============================================================================

-- Safe cleanup for re-runnability
BEGIN EXECUTE IMMEDIATE 'DROP VIEW vw_cuisine_performance'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW vw_daytype_performance'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW vw_top10_restaurants'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW vw_restaurant_performance'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW vw_foodhub_kpis'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE fact_foodhub_orders CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_restaurants CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE stg_foodhub_orders CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE cleaning_audit_log CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/

-- 1. Raw Staging Table (mirrors data/raw/food_order.csv before cleaning)
CREATE TABLE stg_foodhub_orders (
    order_id               NUMBER(10)     NOT NULL,
    customer_id            NUMBER(10)     NOT NULL,
    restaurant_name        VARCHAR2(100)  NOT NULL,
    cuisine_type           VARCHAR2(50)   NOT NULL,
    cost_of_the_order      NUMBER(6, 2)   NOT NULL,
    day_of_the_week        VARCHAR2(15)   NOT NULL,
    rating                 VARCHAR2(20)   NOT NULL,
    food_preparation_time  NUMBER(4)      NOT NULL,
    delivery_time          NUMBER(4)      NOT NULL
);

-- 2. Restaurant Dimension Table (standardized, trimmed restaurant names)
CREATE TABLE dim_restaurants (
    restaurant_id    NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    restaurant_name  VARCHAR2(100) NOT NULL UNIQUE,
    primary_cuisine  VARCHAR2(50)  NOT NULL
);

-- 3. Cleaned Fact Table (FoodHub orders; 'Not given' ratings stored as NULL, never 0)
CREATE TABLE fact_foodhub_orders (
    order_id               NUMBER(10)     PRIMARY KEY,
    customer_id            NUMBER(10)     NOT NULL,
    restaurant_id          NUMBER(10)     NOT NULL REFERENCES dim_restaurants(restaurant_id),
    restaurant_name        VARCHAR2(100)  NOT NULL,
    cuisine_type           VARCHAR2(50)   NOT NULL,
    cost_of_the_order      NUMBER(6, 2)   NOT NULL,
    day_of_the_week        VARCHAR2(15)   NOT NULL,
    rating                 NUMBER(2, 1)   NULL CHECK (rating IS NULL OR (rating BETWEEN 1 AND 5)),
    flag_rating_missing    NUMBER(1)      NOT NULL CHECK (flag_rating_missing IN (0, 1)),
    food_preparation_time  NUMBER(4)      NOT NULL,
    delivery_time          NUMBER(4)      NOT NULL,
    total_time_minutes     NUMBER(4)      NOT NULL,
    is_delayed             NUMBER(1)      NOT NULL CHECK (is_delayed IN (0, 1))
);

-- 4. Cleaning Audit Log Table (Rule 3: rule ID + row count)
CREATE TABLE cleaning_audit_log (
    rule_id        VARCHAR2(20)   PRIMARY KEY,
    action         VARCHAR2(50)   NOT NULL,
    rows_affected  NUMBER(10)     NOT NULL,
    description    VARCHAR2(300)  NOT NULL,
    logged_at      TIMESTAMP      DEFAULT SYSTIMESTAMP NOT NULL
);
