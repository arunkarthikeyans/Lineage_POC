{{
  config(
    materialized='table',
    tags=['analytics', 'fact', 'revenue']
  )
}}

with customers as (
    select * from {{ ref('stg_customers') }}
),

orders as (
    select * from {{ ref('stg_orders') }}
),

order_items as (
    select * from {{ ref('stg_order_items') }}
),

products as (
    select * from {{ ref('stg_products') }}
),

fact_table as (
    select
        -- Surrogate key for fact table
        {{ dbt_utils.generate_surrogate_key([
            'oi.order_item_id',
            'o.order_id',
            'c.customer_id',
            'p.product_id'
        ]) }} as customer_revenue_key,
        
        -- Dimension keys
        c.customer_id,
        o.order_id,
        p.product_id,
        
        -- Date dimension
        o.order_date,
        
        -- Denormalized dimensions (for query performance)
        c.full_name as customer_name,
        c.email as customer_email,
        p.product_name,
        p.category,
        o.order_status,
        
        -- Metrics
        oi.quantity,
        oi.unit_price,
        oi.line_total,
        o.order_amount as order_total,
        
        -- Calculated metrics
        oi.line_total / nullif(o.order_amount, 0) as line_pct_of_order,
        
        -- Metadata
        current_timestamp() as fact_loaded_date
        
    from customers c
    inner join orders o
        on c.customer_id = o.customer_id
    inner join order_items oi
        on o.order_id = oi.order_id
    inner join products p
        on oi.product_id = p.product_id
    where o.is_completed = true  -- Only completed orders
)

select * from fact_table
