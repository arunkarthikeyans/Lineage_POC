{{
  config(
    materialized='table',
    tags=['staging', 'order_items']
  )
}}

with source as (
    select * from {{ source('source_layer', 'order_items_raw') }}
),

transformed as (
    select
        -- Surrogate Key
        {{ dbt_utils.generate_surrogate_key(['order_item_id']) }} as order_item_key,
        
        -- Business Keys
        order_item_id,
        order_id,
        product_id,
        
        -- Metrics
        quantity,
        unit_price,
        quantity * unit_price as line_total,
        
        -- Metadata
        created_date,
        current_timestamp() as stg_loaded_date
        
    from source
    where order_item_id is not null
        and order_id is not null
        and product_id is not null
        and quantity > 0
        and unit_price >= 0
)

select * from transformed
