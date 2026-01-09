{% test not_null_where(model, column_name, condition) %}

  select *
  from {{ model }}
  where {{ column_name }} is null
    and {{ condition }}

{% endtest %}

{% test positive_value(model, column_name) %}

  select *
  from {{ model }}
  where {{ column_name }} < 0

{% endtest %}

{% test revenue_reconciliation(model, order_id_column, order_amount_column, fact_model, fact_order_id_column, fact_amount_column) %}

  with order_totals as (
    select
      {{ order_id_column }},
      {{ order_amount_column }} as expected_amount
    from {{ model }}
  ),

  fact_totals as (
    select
      {{ fact_order_id_column }},
      sum({{ fact_amount_column }}) as actual_amount
    from {{ fact_model }}
    group by {{ fact_order_id_column }}
  ),

  comparison as (
    select
      o.{{ order_id_column }},
      o.expected_amount,
      f.actual_amount,
      abs(o.expected_amount - coalesce(f.actual_amount, 0)) as difference
    from order_totals o
    left join fact_totals f
      on o.{{ order_id_column }} = f.{{ fact_order_id_column }}
    where abs(o.expected_amount - coalesce(f.actual_amount, 0)) > 0.01
  )

  select * from comparison

{% endtest %}
