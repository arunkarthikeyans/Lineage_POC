{{
  config(
    materialized='ephemeral',
    tags=['intermediate']
  )
}}

with customers as (
    select * from {{ ref('stg_customers') }}
),

orders as (
    select * from {{ ref('stg_orders') }}
),

joined as (
    select
        c.customer_id,
        c.full_name as customer_name,
        c.email,
        c.first_name,
        c.last_name,
        
        o.order_id,
        o.order_date,
        o.order_status,
        o.order_amount,
        o.is_completed
        
    from customers c
    inner join orders o
        on c.customer_id = o.customer_id
)

select * from joined
