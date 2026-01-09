{% macro get_lineage_info(model_name) %}
  {# 
    Macro to extract lineage information for a model
    This can be used in documentation to show upstream dependencies
  #}
  {% set lineage_query %}
    select * from {{ ref(model_name) }}
  {% endset %}
  
  {% set results = run_query(lineage_query) %}
  
  {{ log("Lineage info for " ~ model_name, info=True) }}
  
{% endmacro %}

{% macro describe_model(model_name) %}
  {#
    Helper macro for model documentation
    Returns a formatted description with lineage information
  #}
  {{ log("Model: " ~ model_name, info=True) }}
  {{ log("Documentation helper called", info=True) }}
{% endmacro %}
