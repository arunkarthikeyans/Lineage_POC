{{
  config(
    materialized='table',
    tags=['staging', 'products']
  )
}}

with source as (
    select * from {{ source('source_layer', 'products_raw') }}
),

transformed as (
    select
        -- Surrogate Key
        {{ dbt_utils.generate_surrogate_key(['product_id']) }} as product_key,
        
        -- Business Key
        product_id,
        
        -- Standardized fields
        trim(product_name) as product_name,
        upper(trim(category)) as category,
        price,
        
        -- Metadata
        created_date,
        current_timestamp() as stg_loaded_date
        
    from source
    where product_id is not null
        and price >= 0
)

select * from transformed
