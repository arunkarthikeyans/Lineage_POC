-- Column-Level Lineage Analysis Query
-- This query helps trace column dependencies across models
-- Run with: dbt compile --select column_lineage_query
-- Then execute the compiled SQL

-- Example 1: Trace customer_name column from analytics back to source
-- This shows the complete column transformation path

with column_lineage as (
    select
        'customer_order_summary.customer_name' as target_column,
        'int_customer_orders.customer_name' as upstream_column,
        'Direct reference (aliased from full_name)' as transformation,
        1 as lineage_level
    union all
    select
        'int_customer_orders.customer_name',
        'stg_customers.full_name',
        'Aliased column',
        2
    union all
    select
        'stg_customers.full_name',
        'stg_customers.first_name || stg_customers.last_name',
        'Concatenation with space',
        3
    union all
    select
        'stg_customers.first_name',
        'source_layer.customers_raw.first_name',
        'UPPER(TRIM(...)) transformation',
        4
    union all
    select
        'stg_customers.last_name',
        'source_layer.customers_raw.last_name',
        'UPPER(TRIM(...)) transformation',
        4
)
select * from column_lineage
order by lineage_level;

-- Example 2: Trace total_spent calculation
-- Shows how aggregated metrics are derived

select
    'customer_order_summary.total_spent' as metric_column,
    'SUM(CASE WHEN is_completed THEN order_amount ELSE 0 END)' as calculation,
    'int_customer_orders.order_amount' as source_column,
    'int_customer_orders.is_completed' as filter_column,
    'Conditional aggregation on completed orders only' as description;

-- Example 3: Trace email column transformations

select
    'Column: email' as column_name,
    'source_layer.customers_raw.email' as source,
    'stg_customers.email' as staging,
    'LOWER(TRIM(...))' as transformation,
    'int_customer_orders.email' as intermediate,
    'Pass-through (no transformation)' as intermediate_transform,
    'customer_order_summary.email' as analytics,
    'Pass-through (no transformation)' as analytics_transform;

-- Example 4: Column-level impact analysis
-- What columns are affected if we change source_layer.customers_raw.first_name?

select
    'source_layer.customers_raw.first_name' as source_column,
    'stg_customers.first_name' as impacted_column_1,
    'UPPER(TRIM(first_name))' as transformation_1,
    'stg_customers.full_name' as impacted_column_2,
    'Concatenation with last_name' as transformation_2,
    'int_customer_orders.customer_name' as impacted_column_3,
    'Aliased from full_name' as transformation_3,
    'customer_order_summary.customer_name' as impacted_column_4,
    'Pass-through' as transformation_4;

-- Note: For actual runtime column lineage, use:
-- 1. dbt docs (visual interface)
-- 2. manifest.json parsing
-- 3. Snowflake's ACCESS_HISTORY or SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY (if enabled)
-- 4. Third-party tools like dbt Lineage, DataHub, or Monte Carlo
