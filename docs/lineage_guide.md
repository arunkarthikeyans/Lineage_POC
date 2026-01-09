# Data Lineage Guide

## Understanding Lineage in dbt

Data lineage in dbt is automatically generated based on model dependencies using `ref()` and `source()` functions.

## Viewing Lineage

### Method 1: dbt Docs
1. Generate documentation: `dbt docs generate`
2. Serve documentation: `dbt docs serve`
3. Open the lineage graph to visualize dependencies

### Method 2: dbt ls
```bash
# List all models with their dependencies
dbt ls --select +customer_order_summary

# Show upstream dependencies
dbt ls --select customer_order_summary+

# Show downstream dependencies  
dbt ls --select +customer_order_summary
```

### Method 3: Manifest JSON
The `target/manifest.json` file contains complete lineage information in JSON format.

## Lineage Patterns in This Project

### Pattern 1: Source → Staging
- **Source**: `source('source_layer', 'customers_raw')`
- **Model**: `stg_customers`
- **Transformation**: Data cleaning, standardization

### Pattern 2: Staging → Intermediate
- **Models**: `stg_customers`, `stg_orders`
- **Model**: `int_customer_orders`
- **Transformation**: Joins, business logic

### Pattern 3: Intermediate → Analytics
- **Model**: `int_customer_orders`
- **Model**: `customer_order_summary`
- **Transformation**: Aggregations, metrics

### Pattern 4: Multiple Staging → Fact Table
- **Models**: `stg_customers`, `stg_orders`, `stg_order_items`, `stg_products`
- **Model**: `customer_revenue_fact`
- **Transformation**: Complex joins, fact table creation

## Impact Analysis

To understand impact of changes:

```bash
# See what depends on stg_customers
dbt ls --select stg_customers+

# See what stg_customers depends on
dbt ls --select +stg_customers
```

## Best Practices

1. **Always use `ref()`** instead of direct table names
2. **Use `source()` for external tables** to track source dependencies
3. **Document lineage** in YAML files with descriptions
4. **Use tags** to organize models by layer or domain
5. **Regular lineage audits** to ensure accuracy
