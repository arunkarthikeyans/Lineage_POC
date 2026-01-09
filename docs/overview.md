# Snowflake Lineage POC - Overview

## Project Description

This dbt project demonstrates comprehensive data lineage tracking capabilities in a Snowflake-based modern data stack. The project implements a multi-layer architecture (bronze → silver → gold) to showcase how data transformations can be tracked from source to final analytics.

## Architecture

### Layer 1: Source Layer (Bronze)
- Raw operational data from source systems
- Tables: `customers_raw`, `orders_raw`, `products_raw`, `order_items_raw`
- Location: `SOURCE_LAYER` schema

### Layer 2: Staging Layer (Silver)
- Cleaned and standardized data
- Models: `stg_customers`, `stg_orders`, `stg_products`, `stg_order_items`
- Schema: `staging`
- Materialization: Tables

### Layer 3: Intermediate Layer
- Reusable business logic and joins
- Models: `int_customer_orders`
- Schema: `intermediate`
- Materialization: Ephemeral

### Layer 4: Analytics Layer (Gold)
- Business metrics and fact tables
- Models: `customer_order_summary`, `product_sales_analysis`, `customer_revenue_fact`
- Schema: `analytics`
- Materialization: Tables/Views

## Lineage Flow

```
Source Tables → Staging Models → Intermediate Models → Analytics Models
```

### Example Lineage Path:
1. `source_layer.customers_raw` → `stg_customers`
2. `source_layer.orders_raw` → `stg_orders`
3. `stg_customers` + `stg_orders` → `int_customer_orders`
4. `int_customer_orders` → `customer_order_summary`

## Key Features

- **Complete Lineage Tracking**: Full visibility from source to analytics
- **Data Quality Tests**: Built-in tests at each layer
- **Documentation**: Comprehensive YAML documentation for all models
- **Best Practices**: Follows dbt and data engineering best practices

## Usage

1. Install dependencies: `dbt deps`
2. Run models: `dbt run`
3. Run tests: `dbt test`
4. Generate docs: `dbt docs generate && dbt docs serve`
