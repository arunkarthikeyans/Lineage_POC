# Column-Level Lineage Guide

This guide explains how to answer column-level lineage questions in your dbt project.

## Understanding Column-Level Lineage

Column-level lineage shows the exact path that individual columns take through your data transformations. For example:
- Where did `customer_name` in `customer_order_summary` come from?
- Which source columns contribute to `total_spent`?
- What transformations were applied to `email` column?

## Methods to Answer Column-Level Questions

### Method 1: dbt Docs (Visual Column Lineage)

**dbt 1.5+** includes column-level lineage in the docs interface.

1. **Generate and serve docs:**
   ```bash
   dbt docs generate
   dbt docs serve
   ```

2. **View column lineage:**
   - Click on any model in the docs
   - Navigate to the "Columns" tab
   - Click on any column name
   - See upstream/downstream column dependencies
   - Visual graph shows column flow

**Example:** Click on `customer_order_summary.customer_name` to see it traces back to:
- `int_customer_orders.customer_name` →
- `stg_customers.full_name` →
- Derived from `first_name` + `last_name` →
- `source_layer.customers_raw.first_name` + `last_name`

### Method 2: Analyze SQL Code Directly

The SQL code in each model explicitly shows column transformations:

#### Example: Tracking `customer_name`

**Step 1:** Look at `customer_order_summary.sql`:
```sql
select
    customer_name,  -- This column
    ...
from {{ ref('int_customer_orders') }}
```

**Step 2:** Check `int_customer_orders.sql`:
```sql
select
    c.full_name as customer_name,  -- Maps full_name to customer_name
    ...
from customers c
```

**Step 3:** Check `stg_customers.sql`:
```sql
select
    upper(trim(first_name)) || ' ' || upper(trim(last_name)) as full_name,
    ...
from source
```

**Step 4:** Source definition shows:
- `first_name` from `source_layer.customers_raw`
- `last_name` from `source_layer.customers_raw`

**Column Lineage Path:**
```
source_layer.customers_raw.first_name 
  → stg_customers.first_name (UPPER(TRIM(...)))
  → stg_customers.full_name (concatenated with last_name)
  → int_customer_orders.customer_name (aliased)
  → customer_order_summary.customer_name
```

### Method 3: Query Manifest JSON

The `target/manifest.json` contains detailed column-level information.

**Python script example:**
```python
import json

with open('target/manifest.json', 'r') as f:
    manifest = json.load(f)

# Find a model
model = manifest['nodes']['model.snowflake_lineage_poc.stg_customers']

# Get column information
columns = model.get('columns', {})
for col_name, col_info in columns.items():
    print(f"{col_name}: {col_info.get('description', 'No description')}")
```

### Method 4: Using dbt-codegen Package

The `codegen` package (already in your `packages.yml`) can help generate column documentation.

```bash
# Generate source YAML with column details
dbt run-operation generate_source --args '{schema_name: SOURCE_LAYER, database_name: LINEAGE_POC_DB, table_names: [CUSTOMERS_RAW]}'
```

### Method 5: Custom Column Lineage Query

Use the provided Python script to query column lineage programmatically:

```bash
# Install dependencies (if needed)
pip install -r requirements.txt

# Query specific column
python scripts/query_column_lineage.py customer_order_summary customer_name

# List all columns in a model
python scripts/query_column_lineage.py stg_customers --list
```

### Method 6: SQL Analysis Query

Compile and run the column lineage analysis query:

```bash
dbt compile --select column_lineage_query
```

Then execute the compiled SQL from `target/compiled/snowflake_lineage_poc/analyses/column_lineage_query.sql` in Snowflake.
