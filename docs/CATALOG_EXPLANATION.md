# Understanding catalog.json for Column-Level Lineage

## What is catalog.json?

`catalog.json` is a dbt artifact that contains **actual database schema information** - the real column names, data types, and metadata from your Snowflake database after models have been built.

## Difference: manifest.json vs catalog.json

| Feature | manifest.json | catalog.json |
|---------|---------------|--------------|
| **Purpose** | Model definitions, dependencies, documentation | Actual database schema, column types |
| **Source** | From your dbt project files (SQL + YAML) | From querying Snowflake INFORMATION_SCHEMA |
| **Column Types** | From YAML documentation | Actual data types from database |
| **Column Names** | From SQL/model definitions | Actual column names in database |
| **When Created** | After `dbt compile` or `dbt docs generate` | After `dbt docs generate` (queries database) |

## Why catalog.json is Important for Column Lineage

### 1. **Actual Data Types**
- Provides real data types from Snowflake (VARCHAR, NUMBER, DATE, etc.)
- Helps understand data transformations and type conversions

### 2. **Complete Column Information**
- Contains all columns that actually exist in your database tables
- Includes columns that might not be documented in YAML

### 3. **Accurate Column Mapping**
- Maps model names to actual database table/view names
- Shows real column names (case-sensitive, exact names)

### 4. **Schema Validation**
- Verifies that models match actual database structure
- Helps identify schema drift

## How catalog.json is Used in This Project

### In the FastAPI Application (`app.py`)

The `get_model_columns()` function uses both files:

```python
def get_model_columns(manifest: Dict, catalog: Dict, model_name: str):
    columns_info = {}
    
    # From manifest: Get documentation and descriptions
    if manifest and model_key in manifest.get('nodes', {}):
        node = manifest['nodes'][model_key]
        columns_info = node.get('columns', {})  # YAML documentation
    
    # From catalog: Get actual data types and schema
    if catalog and model_key in catalog.get('nodes', {}):
        catalog_node = catalog['nodes'][model_key]
        for col_name, col_data in catalog_node.get('columns', {}).items():
            columns_info[col_name]['data_type'] = col_data.get('type', 'Unknown')
            columns_info[col_name]['index'] = col_data.get('index', 0)
    
    return columns_info
```

### Combined Information

The application combines:
- **From manifest.json**: Column descriptions, business logic, transformations
- **From catalog.json**: Actual data types, column order, database metadata

## How to Generate catalog.json

### Method 1: Generate with dbt docs (Recommended)

```bash
dbt docs generate
```

This command:
1. Compiles all models
2. Queries Snowflake INFORMATION_SCHEMA
3. Creates both `manifest.json` AND `catalog.json`

### Method 2: Using dbt show

```bash
dbt show --select customer_order_summary
```

This will query the database and can help populate catalog information.

## catalog.json Structure

Example structure:

```json
{
  "nodes": {
    "model.snowflake_lineage_poc.stg_customers": {
      "metadata": {
        "type": "Table",
        "schema": "STAGING",
        "name": "STG_CUSTOMERS",
        "database": "LINEAGE_POC_DB"
      },
      "columns": {
        "CUSTOMER_KEY": {
          "type": "VARCHAR(16777216)",
          "index": 0,
          "name": "CUSTOMER_KEY",
          "comment": null
        },
        "CUSTOMER_ID": {
          "type": "VARCHAR(16777216)",
          "index": 1,
          "name": "CUSTOMER_ID",
          "comment": null
        },
        "FIRST_NAME": {
          "type": "VARCHAR(16777216)",
          "index": 2,
          "name": "FIRST_NAME",
          "comment": null
        }
      }
    }
  },
  "sources": {
    "source.snowflake_lineage_poc.source_layer.customers_raw": {
      "metadata": {
        "type": "Table",
        "schema": "SOURCE_LAYER",
        "name": "CUSTOMERS_RAW",
        "database": "LINEAGE_POC_DB"
      },
      "columns": {
        "CUSTOMER_ID": {
          "type": "VARCHAR(16777216)",
          "index": 0
        }
      }
    }
  }
}
```

## Using catalog.json for Column-Level Lineage

### Example Query

```python
import json

with open('target/catalog.json', 'r') as f:
    catalog = json.load(f)

# Get actual column types for a model
model_key = "model.snowflake_lineage_poc.stg_customers"
if model_key in catalog.get('nodes', {}):
    node = catalog['nodes'][model_key]
    columns = node.get('columns', {})
    
    for col_name, col_info in columns.items():
        print(f"{col_name}: {col_info.get('type')}")  # Actual database type
        print(f"  Index: {col_info.get('index')}")    # Column position
```

### Benefits for Lineage

1. **Type Checking**: Verify data types match expectations
2. **Column Existence**: Confirm columns actually exist in database
3. **Schema Drift Detection**: Compare catalog vs manifest
4. **Type Transformations**: Track type changes through pipeline

## When catalog.json is Not Available

If `catalog.json` doesn't exist or is outdated:

1. **The application still works** - Uses manifest.json for column info
2. **Missing data types** - Will show "Unknown" instead of actual types
3. **Limited validation** - Can't verify actual database schema

### Regenerate catalog.json

```bash
# Make sure models are built
dbt run

# Generate catalog by querying database
dbt docs generate
```

## Best Practices

1. **Regular Updates**: Run `dbt docs generate` after model changes
2. **Version Control**: Consider committing catalog.json (or at least reviewing it)
3. **CI/CD Integration**: Generate catalog.json in your pipeline
4. **Schema Validation**: Compare manifest vs catalog to catch drift

## Troubleshooting

### catalog.json is empty or missing columns

**Causes:**
- Models haven't been built yet (`dbt run`)
- Database connection issues during `dbt docs generate`
- Permissions to query INFORMATION_SCHEMA

**Solution:**
```bash
# 1. Build models first
dbt run

# 2. Then generate catalog
dbt docs generate
```

### catalog.json is outdated

**Solution:**
```bash
# Regenerate after model changes
dbt run
dbt docs generate
```

### Column types don't match

**Check:**
- Compare manifest.json (expected) vs catalog.json (actual)
- Look for schema drift
- Verify model SQL matches database schema

## Integration with Column-Level Lineage Tool

The FastAPI application (`app.py`) uses catalog.json to:

1. **Provide accurate data types** when users ask about columns
2. **Validate column existence** before tracing lineage
3. **Show complete column information** combining docs + schema
4. **Answer "What columns are in model X?"** with actual schema

## Example: Combined Information

When you ask "What columns are in stg_customers?", the tool returns:

**From manifest.json:**
- Column descriptions
- Business logic
- Transformation notes

**From catalog.json:**
- Actual data types (VARCHAR, NUMBER, etc.)
- Column order/index
- Exact column names (case-sensitive)

**Combined Result:**
```json
{
  "name": "customer_id",
  "description": "Business key from source system",  // From manifest
  "data_type": "VARCHAR(16777216)",                  // From catalog
  "index": 1                                         // From catalog
}
```

This gives you the complete picture for column-level lineage analysis!
