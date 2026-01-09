-- Test to ensure revenue reconciliation between orders and fact table

with order_totals as (
    select
        order_id,
        order_amount
    from {{ ref('stg_orders') }}
    where is_completed = true
),

fact_totals as (
    select
        order_id,
        sum(line_total) as calculated_order_total
    from {{ ref('customer_revenue_fact') }}
    group by order_id
),

comparison as (
    select
        o.order_id,
        o.order_amount as expected_amount,
        f.calculated_order_total as actual_amount,
        abs(o.order_amount - f.calculated_order_total) as difference
    from order_totals o
    left join fact_totals f
        on o.order_id = f.order_id
    where abs(o.order_amount - coalesce(f.calculated_order_total, 0)) > 0.01
)

select * from comparison
