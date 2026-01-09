{% macro get_column_lineage(model_name, column_name) %}
  {#
    Macro to help trace column lineage.
    This is a helper that can be used in documentation or analysis queries.
    
    Usage in SQL:
    {{ get_column_lineage('customer_order_summary', 'customer_name') }}
  #}
  
  {% set column_lineage_map = {
    'customer_order_summary.customer_name': {
      'upstream': 'int_customer_orders.customer_name',
      'transformation': 'Direct reference (aliased)',
      'source_columns': ['stg_customers.full_name', 'stg_customers.first_name', 'stg_customers.last_name'],
      'source_table': 'source_layer.customers_raw'
    },
    'customer_order_summary.total_spent': {
      'upstream': 'int_customer_orders.order_amount',
      'transformation': 'SUM(CASE WHEN is_completed THEN order_amount ELSE 0 END)',
      'source_columns': ['stg_orders.order_amount', 'stg_orders.is_completed'],
      'source_table': 'source_layer.orders_raw'
    },
    'customer_order_summary.email': {
      'upstream': 'int_customer_orders.email',
      'transformation': 'Pass-through',
      'source_columns': ['stg_customers.email'],
      'source_table': 'source_layer.customers_raw',
      'source_transformation': 'LOWER(TRIM(email))'
    }
  } %}
  
  {% set key = model_name ~ '.' ~ column_name %}
  {% set lineage = column_lineage_map.get(key, {}) %}
  
  {% if lineage %}
    {{ log("Column: " ~ key, info=True) }}
    {{ log("Upstream: " ~ lineage.get('upstream', 'Unknown'), info=True) }}
    {{ log("Transformation: " ~ lineage.get('transformation', 'None'), info=True) }}
    {{ log("Source Columns: " ~ lineage.get('source_columns', []) | join(', '), info=True) }}
  {% else %}
    {{ log("Column lineage not found for: " ~ key, info=True) }}
  {% endif %}
  
  {{ return(lineage) }}
{% endmacro %}
