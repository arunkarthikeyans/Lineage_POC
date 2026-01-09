{{
  config(
    materialized='table',
    tags=['staging', 'orders']
  )
}}

with source as (
    select * from {{ source('source_layer', 'orders_raw') }}
),

transformed as (
    select
        -- Surrogate Key
        {{ dbt_utils.generate_surrogate_key(['order_id']) }} as order_key,
        
        -- Business Key
        order_id,
        customer_id,
        
        -- Date fields
        order_date,
        
        -- Standardized fields
        upper(trim(order_status)) as order_status,
        order_amount,
        
        -- Derived fields
        case 
            when upper(order_status) = 'COMPLETED' then true 
            else false 
        end as is_completed,
        
        -- Metadata
        created_date,
        current_timestamp() as stg_loaded_date
        
    from source
    where order_id is not null
        and customer_id is not null
        and order_amount >= 0  -- Basic data quality check
)

select * from transformed
