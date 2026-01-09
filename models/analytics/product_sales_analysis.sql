{{
  config(
    materialized='view',
    tags=['analytics', 'product']
  )
}}

with products as (
    select * from {{ ref('stg_products') }}
),

order_items as (
    select * from {{ ref('stg_order_items') }}
),

orders as (
    select * from {{ ref('stg_orders') }}
    where is_completed = true  -- Only include completed orders
),

product_sales as (
    select
        p.product_id,
        p.product_name,
        p.category,
        p.price as current_price,
        
        -- Sales metrics
        count(distinct oi.order_id) as times_ordered,
        sum(oi.quantity) as total_quantity_sold,
        sum(oi.line_total) as total_revenue,
        avg(oi.quantity) as avg_quantity_per_order,
        
        -- Performance indicators
        case
            when sum(oi.line_total) >= 5000 then 'TOP_SELLER'
            when sum(oi.line_total) >= 1000 then 'GOOD_PERFORMER'
            when sum(oi.line_total) >= 100 then 'MODERATE'
            else 'LOW_PERFORMER'
        end as performance_category
        
    from products p
    left join order_items oi
        on p.product_id = oi.product_id
    left join orders o
        on oi.order_id = o.order_id
    group by 1, 2, 3, 4
)

select * from product_sales
