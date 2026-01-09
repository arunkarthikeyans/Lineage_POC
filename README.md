# Snowflake Lineage POC - dbt Project

A comprehensive Proof of Concept (POC) demonstrating data lineage tracking capabilities in a modern data stack using dbt (data build tool) and Snowflake.

## 📋 Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Key Features](#key-features)
- [Data Lineage](#data-lineage)
- [Running the Project](#running-the-project)
- [Documentation](#documentation)
- [Testing](#testing)
- [Contributing](#contributing)

## 🎯 Overview

This project demonstrates end-to-end data lineage tracking from raw source data through staging, intermediate, and analytics layers. It implements best practices for:

- **Data Transformation**: Multi-layer transformation pipeline
- **Data Quality**: Comprehensive testing at each layer
- **Lineage Tracking**: Complete visibility of data flow
- **Documentation**: Self-documenting data models

## 📁 Project Structure

```
snowflake-lineage-poc-dbt/
├── README.md                          # This file
├── dbt_project.yml                    # Main dbt project configuration
├── profiles.yml                       # Snowflake connection profiles
├── packages.yml                       # dbt package dependencies
├── .gitignore                        # Git ignore rules
│
├── models/                           # dbt models
│   ├── sources.yml                   # Source table definitions
│   ├── staging/                      # Staging layer models
│   │   ├── _staging.yml
│   │   ├── stg_customers.sql
│   │   ├── stg_orders.sql
│   │   ├── stg_products.sql
│   │   └── stg_order_items.sql
│   ├── intermediate/                 # Intermediate models
│   │   ├── _intermediate.yml
│   │   └── int_customer_orders.sql
│   └── analytics/                    # Analytics layer models
│       ├── _analytics.yml
│       ├── customer_order_summary.sql
│       ├── product_sales_analysis.sql
│       └── customer_revenue_fact.sql
│
├── tests/                            # Custom tests
│   ├── singular/                     # Singular tests
│   │   ├── test_no_orphaned_orders.sql
│   │   └── test_customer_email_format.sql
│   └── generic/                      # Generic tests
│       └── test_revenue_reconciliation.sql
│
├── macros/                           # Reusable macros
│   ├── generate_schema_name.sql
│   ├── custom_tests.sql
│   └── documentation_helpers.sql
│
├── analyses/                         # Analysis queries
│   └── lineage_exploration.sql
│
├── seeds/                            # Seed data
│   └── sample_data_for_testing.csv
│
├── snapshots/                        # SCD Type 2 snapshots
│   └── customer_snapshot.sql
│
└── docs/                             # Project documentation
    ├── overview.md
    ├── lineage_guide.md
    └── setup_instructions.md
```

## 🏗️ Architecture

### Layer 1: Source Layer (Bronze)
Raw operational data from source systems:
- `customers_raw` - Customer master data
- `orders_raw` - Order transactions
- `products_raw` - Product catalog
- `order_items_raw` - Order line items

### Layer 2: Staging Layer (Silver)
Cleaned and standardized data:
- `stg_customers` - Standardized customer data
- `stg_orders` - Standardized order data
- `stg_products` - Standardized product data
- `stg_order_items` - Standardized order items

### Layer 3: Intermediate Layer
Reusable business logic:
- `int_customer_orders` - Customer-order join logic

### Layer 4: Analytics Layer (Gold)
Business metrics and fact tables:
- `customer_order_summary` - Customer-level aggregations
- `product_sales_analysis` - Product performance metrics
- `customer_revenue_fact` - Detailed revenue fact table

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Snowflake account
- dbt-core and dbt-snowflake installed

### Installation

1. **Install dependencies:**
   ```bash
   pip install dbt-core dbt-snowflake
   ```

2. **Configure Snowflake connection:**
   Set environment variables (see `docs/setup_instructions.md`):
   ```bash
   export SNOWFLAKE_ACCOUNT="your_account"
   export SNOWFLAKE_USER="your_username"
   export SNOWFLAKE_PASSWORD="your_password"
   export SNOWFLAKE_ROLE="ACCOUNTADMIN"
   export SNOWFLAKE_WAREHOUSE="COMPUTE_WH"
   ```

3. **Install dbt packages:**
   ```bash
   dbt deps
   ```

4. **Test connection:**
   ```bash
   dbt debug
   ```

5. **Run models:**
   ```bash
   dbt run
   ```

6. **Run tests:**
   ```bash
   dbt test
   ```

7. **Generate documentation:**
   ```bash
   dbt docs generate
   dbt docs serve
   ```

For detailed setup instructions, see [docs/setup_instructions.md](docs/setup_instructions.md).

## ✨ Key Features

### 1. Complete Lineage Tracking
- Full visibility from source to analytics
- Automatic lineage generation using `ref()` and `source()`
- Visual lineage graphs in dbt docs

### 2. Data Quality Assurance
- Built-in tests at each layer
- Custom singular and generic tests
- Data freshness monitoring
- Referential integrity checks

### 3. Best Practices Implementation
- Multi-layer architecture (Bronze → Silver → Gold)
- Proper use of materializations (tables, views, ephemeral)
- Comprehensive YAML documentation
- Tag-based organization

### 4. Reusability
- Custom macros for common patterns
- Intermediate models for shared logic
- Modular design

## 📊 Data Lineage

### Viewing Lineage

**Using dbt Docs (Recommended):**
```bash
dbt docs generate
dbt docs serve
```
Open the browser to view interactive lineage graphs.

**Using dbt CLI:**
```bash
# Show downstream dependencies
dbt ls --select customer_order_summary+

# Show upstream dependencies
dbt ls --select +customer_order_summary
```

### Example Lineage Flow

```
source_layer.customers_raw
    ↓
stg_customers
    ↓
int_customer_orders ← stg_orders
    ↓
customer_order_summary
```

For detailed lineage information, see [docs/lineage_guide.md](docs/lineage_guide.md).

## 🔧 Running the Project

### Run Specific Models

```bash
# Run a single model
dbt run --select stg_customers

# Run models by tag
dbt run --select tag:staging

# Run with downstream dependencies
dbt run --select +customer_order_summary

# Run with upstream dependencies
dbt run --select customer_order_summary+
```

### Run Tests

```bash
# Run all tests
dbt test

# Test specific model
dbt test --select stg_customers

# Run singular tests only
dbt test --select test_type:singular
```

### Full Refresh

```bash
# Full refresh of incremental models
dbt run --full-refresh
```

## 📚 Documentation

Comprehensive documentation is available in the `docs/` directory:

- **[Overview](docs/overview.md)** - Project overview and architecture
- **[Lineage Guide](docs/lineage_guide.md)** - Understanding and using data lineage
- **[Setup Instructions](docs/setup_instructions.md)** - Detailed setup guide

Additionally, model-specific documentation is available in YAML files and can be viewed using `dbt docs serve`.

## 🧪 Testing

The project includes multiple types of tests:

### Built-in Tests
- `unique` - Ensures uniqueness
- `not_null` - Validates non-null values
- `relationships` - Referential integrity
- `accepted_values` - Value validation

### Custom Tests
- `test_no_orphaned_orders` - Ensures all orders have valid customers
- `test_customer_email_format` - Validates email format
- `test_revenue_reconciliation` - Revenue reconciliation between layers

### Running Tests

```bash
# Run all tests
dbt test

# Run tests for specific model
dbt test --select stg_customers

# Store test failures
dbt test --store-failures
```

## 📦 Dependencies

This project uses the following dbt packages (defined in `packages.yml`):

- **dbt_utils** (v1.1.1) - Utility macros
- **dbt_expectations** (v0.10.1) - Great Expectations integration
- **codegen** (v0.12.1) - Code generation utilities

## 🔐 Security Notes

- **Never commit `profiles.yml`** if it contains real credentials
- Use environment variables for sensitive information
- The `.gitignore` file excludes credential files by default

## 🤝 Contributing

When contributing to this project:

1. Follow the existing code structure
2. Add appropriate tests for new models
3. Update documentation in YAML files
4. Ensure lineage is properly tracked using `ref()` and `source()`
5. Run tests before committing: `dbt test`

## 📝 License

This is a POC project for demonstration purposes.

## 🆘 Support

For issues or questions:
1. Check the [setup instructions](docs/setup_instructions.md)
2. Review the [lineage guide](docs/lineage_guide.md)
3. Run `dbt debug` to diagnose connection issues

## 📈 Next Steps

- Extend with additional source systems
- Add more analytics models
- Implement incremental models for large datasets
- Set up CI/CD pipeline
- Integrate with data catalog tools

---

**Project Version:** 1.0.0  
**Last Updated:** 2024  
**Maintained by:** Data Engineering Team
