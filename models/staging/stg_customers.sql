{{
  config(
    materialized='table',
    tags=['staging', 'customer', 'pii']
  )
}}

with source as (
    select * from {{ source('source_layer', 'customers_raw') }}
),

transformed as (
    select
        -- Surrogate Key
        {{ dbt_utils.generate_surrogate_key(['customer_id']) }} as customer_key,
        
        -- Business Key
        customer_id,
        
        -- Standardized fields
        upper(trim(first_name)) as first_name,
        upper(trim(last_name)) as last_name,
        lower(trim(email)) as email,
        phone,
        
        -- Derived fields
        upper(trim(first_name)) || ' ' || upper(trim(last_name)) as full_name,
        
        -- Metadata
        created_date,
        updated_date,
        current_timestamp() as stg_loaded_date
        
    from source
    where customer_id is not null  -- Basic data quality filter
)

select * from transformed
