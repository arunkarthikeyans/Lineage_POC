-- Test to ensure no orders exist without a valid customer
-- This validates referential integrity

select
    order_id,
    customer_id
from {{ ref('stg_orders') }} o
where not exists (
    select 1
    from {{ ref('stg_customers') }} c
    where o.customer_id = c.customer_id
)
