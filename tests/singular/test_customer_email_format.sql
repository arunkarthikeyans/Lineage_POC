-- Test to validate email format in staging customers

select
    customer_id,
    email
from {{ ref('stg_customers') }}
where email not like '%@%.%'
   or email is null
