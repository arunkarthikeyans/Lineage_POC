# Setup Instructions

## Prerequisites

- Python 3.8 or higher
- Snowflake account with appropriate permissions
- Git (for version control)

## Step 1: Install Python Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dbt and Snowflake adapter
pip install dbt-core dbt-snowflake
```

## Step 2: Configure Snowflake Connection

**📖 For detailed connection setup instructions, see [Connection Setup Guide](connection_setup.md)**

The project supports multiple authentication methods and environment configurations. Quick setup:

### Basic Setup (Username/Password)

Set the following environment variables:

```bash
# Windows PowerShell
$env:SNOWFLAKE_ACCOUNT = "your_account"
$env:SNOWFLAKE_USER = "your_username"
$env:SNOWFLAKE_PASSWORD = "your_password"
$env:SNOWFLAKE_ROLE = "ACCOUNTADMIN"  # Optional
$env:SNOWFLAKE_WAREHOUSE = "COMPUTE_WH"  # Optional
$env:SNOWFLAKE_DATABASE = "LINEAGE_POC_DB"  # Optional

# Linux/macOS
export SNOWFLAKE_ACCOUNT="your_account"
export SNOWFLAKE_USER="your_username"
export SNOWFLAKE_PASSWORD="your_password"
export SNOWFLAKE_ROLE="ACCOUNTADMIN"
export SNOWFLAKE_WAREHOUSE="COMPUTE_WH"
export SNOWFLAKE_DATABASE="LINEAGE_POC_DB"
```

**Account Identifier Format:**
- **AWS**: `xy12345` (identifier only)
- **Azure**: `xy12345.east-us-2.azure`
- **GCP**: `xy12345.us-central1.gcp`

### Available Environments

The updated configuration includes three environments:
- **dev** (default): Development environment
- **staging**: Staging environment  
- **prod**: Production environment

Use with: `dbt run --target staging` or `dbt run --target prod`

### Alternative Authentication Methods

See [Connection Setup Guide](connection_setup.md) for:
- Key Pair Authentication (more secure)
- SSO/External Browser Authentication
- Advanced configuration options
- Proxy settings
- Troubleshooting guide

## Step 3: Set Up Snowflake Database

Run these SQL commands in Snowflake:

```sql
-- Create database
CREATE DATABASE IF NOT EXISTS LINEAGE_POC_DB;

-- Create schemas
CREATE SCHEMA IF NOT EXISTS LINEAGE_POC_DB.SOURCE_LAYER;
CREATE SCHEMA IF NOT EXISTS LINEAGE_POC_DB.DBT_DEV;
CREATE SCHEMA IF NOT EXISTS LINEAGE_POC_DB.STAGING;
CREATE SCHEMA IF NOT EXISTS LINEAGE_POC_DB.INTERMEDIATE;
CREATE SCHEMA IF NOT EXISTS LINEAGE_POC_DB.ANALYTICS;
CREATE SCHEMA IF NOT EXISTS LINEAGE_POC_DB.SNAPSHOTS;
CREATE SCHEMA IF NOT EXISTS LINEAGE_POC_DB.TEST_RESULTS;

-- Create sample source tables (you'll need to populate these)
CREATE TABLE IF NOT EXISTS LINEAGE_POC_DB.SOURCE_LAYER.CUSTOMERS_RAW (
    customer_id VARCHAR PRIMARY KEY,
    first_name VARCHAR,
    last_name VARCHAR,
    email VARCHAR,
    phone VARCHAR,
    created_date TIMESTAMP,
    updated_date TIMESTAMP
);

CREATE TABLE IF NOT EXISTS LINEAGE_POC_DB.SOURCE_LAYER.ORDERS_RAW (
    order_id VARCHAR PRIMARY KEY,
    customer_id VARCHAR,
    order_date DATE,
    order_status VARCHAR,
    order_amount DECIMAL(10,2),
    created_date TIMESTAMP
);

CREATE TABLE IF NOT EXISTS LINEAGE_POC_DB.SOURCE_LAYER.PRODUCTS_RAW (
    product_id VARCHAR PRIMARY KEY,
    product_name VARCHAR,
    category VARCHAR,
    price DECIMAL(10,2),
    created_date TIMESTAMP
);

CREATE TABLE IF NOT EXISTS LINEAGE_POC_DB.SOURCE_LAYER.ORDER_ITEMS_RAW (
    order_item_id VARCHAR PRIMARY KEY,
    order_id VARCHAR,
    product_id VARCHAR,
    quantity INTEGER,
    unit_price DECIMAL(10,2),
    created_date TIMESTAMP
);
```

## Step 4: Install dbt Dependencies

```bash
dbt deps
```

This installs packages defined in `packages.yml`:
- dbt_utils
- dbt_expectations
- codegen

## Step 5: Test Connection

```bash
dbt debug
```

This will:
- Validate connection to Snowflake
- Check project configuration
- Verify dependencies

## Step 6: Run Models

```bash
# Run all models
dbt run

# Run specific model
dbt run --select stg_customers

# Run models by tag
dbt run --select tag:staging

# Run models with downstream dependencies
dbt run --select +customer_order_summary
```

## Step 7: Run Tests

```bash
# Run all tests
dbt test

# Run tests for specific model
dbt test --select stg_customers

# Run singular tests only
dbt test --select test_type:singular
```

## Step 8: Generate Documentation

```bash
# Generate documentation
dbt docs generate

# Serve documentation locally
dbt docs serve
```

This opens a web interface showing:
- Model documentation
- **Lineage graph** (visual representation of dependencies)
- Test results
- Source freshness

## Step 9: Populate Sample Data

Before running models, populate source tables with sample data. You can use the provided CSV seed file or insert sample data manually.

## Troubleshooting

### Connection Issues
- Verify environment variables are set correctly
- Check Snowflake account identifier format
- Ensure user has necessary permissions

### Compilation Errors
- Run `dbt deps` to ensure all packages are installed
- Check that all referenced models exist
- Verify YAML syntax

### Test Failures
- Review test results in `target/` directory
- Check `test_results` schema for stored failures
- Verify source data quality

## Next Steps

1. Explore the lineage graph in dbt docs
2. Modify models to see lineage changes
3. Add custom tests for your use case
4. Extend the project with additional models
