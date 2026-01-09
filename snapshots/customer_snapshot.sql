{% snapshot customer_snapshot %}

    {{
        config(
          target_schema='snapshots',
          unique_key='customer_id',
          strategy='timestamp',
          updated_at='updated_date',
        )
    }}

    select * from {{ source('source_layer', 'customers_raw') }}

{% endsnapshot %}
