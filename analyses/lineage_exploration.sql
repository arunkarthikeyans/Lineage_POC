-- Analysis: Explore data lineage relationships
-- This SQL file demonstrates how to query and explore the lineage graph
-- Run with: dbt compile --select lineage_exploration
-- Then execute the compiled SQL from target/compiled/snowflake_lineage_poc/analyses/lineage_exploration.sql

-- Example 1: Trace data flow from source to analytics
-- This query demonstrates the lineage path by showing how data flows
-- through each layer of the transformation pipeline

-- Revenue flow from source to analytics layer
-- Path: source_layer.orders_raw -> stg_orders -> customer_revenue_fact

select 
    'Data Lineage Flow Example' as analysis_type,
    'SOURCE_LAYER.ORDERS_RAW' as source_table,
    'STAGING.STG_ORDERS' as staging_table,
    'ANALYTICS.CUSTOMER_REVENUE_FACT' as analytics_table,
    'Demonstrates complete lineage from source to fact table' as description;

-- Example 2: Customer data lineage path
-- Path: source_layer.customers_raw -> stg_customers -> int_customer_orders -> customer_order_summary

select 
    'Customer Lineage Path' as lineage_path,
    'SOURCE_LAYER.CUSTOMERS_RAW' as layer_1_source,
    'STAGING.STG_CUSTOMERS' as layer_2_staging,
    'INTERMEDIATE.INT_CUSTOMER_ORDERS' as layer_3_intermediate,
    'ANALYTICS.CUSTOMER_ORDER_SUMMARY' as layer_4_analytics;

-- Example 3: Explore actual data through the lineage
-- This query can be compiled and run to see data flow through the pipeline
-- Uncomment and run after populating source data

/*
-- Count records at each layer to verify data flow
with source_count as (
    select count(*) as cnt, 'SOURCE' as layer from {{ source('source_layer', 'customers_raw') }}
),
staging_count as (
    select count(*) as cnt, 'STAGING' as layer from {{ ref('stg_customers') }}
),
analytics_count as (
    select count(*) as cnt, 'ANALYTICS' as layer from {{ ref('customer_order_summary') }}
)
select * from source_count
union all
select * from staging_count
union all
select * from analytics_count;
*/

-- Note: To explore actual lineage in dbt, use:
-- 1. dbt docs generate && dbt docs serve (visual graph)
-- 2. dbt ls --select +model_name (CLI lineage)
-- 3. Check target/manifest.json for complete lineage JSON
