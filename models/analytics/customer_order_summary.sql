{{
  config(
    materialized='view',
    tags=['analytics', 'customer']
  )
}}

with customer_orders as (
    select * from {{ ref('int_customer_orders') }}
),

aggregated as (
    select
        customer_id,
        customer_name,
        email,
        
        -- Order metrics
        count(distinct order_id) as total_orders,
        sum(case when is_completed then order_amount else 0 end) as total_spent,
        avg(case when is_completed then order_amount else null end) as avg_order_value,
        
        -- Date metrics
        min(order_date) as first_order_date,
        max(order_date) as last_order_date,
        datediff(day, max(order_date), current_date()) as days_since_last_order,
        
        -- Customer segmentation
        case
            when sum(case when is_completed then order_amount else 0 end) >= 1000 then 'VIP'
            when sum(case when is_completed then order_amount else 0 end) >= 500 then 'HIGH_VALUE'
            when sum(case when is_completed then order_amount else 0 end) >= 100 then 'MEDIUM_VALUE'
            else 'LOW_VALUE'
        end as customer_segment
        
    from customer_orders
    group by 1, 2, 3
)

select * from aggregated
