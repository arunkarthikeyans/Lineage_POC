# Column-Level Lineage Examples

Practical examples of answering column-level lineage questions in this project.

## Common Questions and Answers

### Question 1: Where does `customer_name` in `customer_order_summary` come from?

**Answer using SQL Code Analysis:**

1. **Check `customer_order_summary.sql`:**
   ```sql
   select customer_name, ... from {{ ref('int_customer_orders') }}
   ```
   → Comes from `int_customer_orders`

2. **Check `int_customer_orders.sql`:**
   ```sql
   select c.full_name as customer_name, ...
   ```
   → Maps `full_name` to `customer_name`, comes from `stg_customers`

3. **Check `stg_customers.sql`:**
   ```sql
   select upper(trim(first_name)) || ' ' || upper(trim(last_name)) as full_name, ...
   ```
   → Derived from `first_name` and `last_name` with transformations

4. **Source:** `source_layer.customers_raw.first_name` and `last_name`

**Complete Path:**
```
source_layer.customers_raw.first_name (raw)
  ↓ UPPER(TRIM(...))
stg_customers.first_name (standardized)
  ↓ Concatenation: first_name || ' ' || last_name
stg_customers.full_name (derived)
  ↓ Alias
int_customer_orders.customer_name (aliased)
  ↓ Pass-through
customer_order_summary.customer_name (final)
```

---

### Question 2: How is `total_spent` calculated in `customer_order_summary`?

**Answer:**

```sql
-- From customer_order_summary.sql
sum(case when is_completed then order_amount else 0 end) as total_spent
```

**Column Lineage:**
- `total_spent` = Aggregation of `order_amount` where `is_completed = true`
- `order_amount` comes from `int_customer_orders.order_amount`
- `is_completed` comes from `int_customer_orders.is_completed`
- Both originate from `stg_orders`:
  - `order_amount` → `source_layer.orders_raw.order_amount`
  - `is_completed` → Derived from `source_layer.orders_raw.order_status` (CASE WHEN status = 'COMPLETED')

**Formula:**
```
total_spent = SUM(
  CASE 
    WHEN order_status = 'COMPLETED' 
    THEN order_amount 
    ELSE 0 
  END
)
```

---

### Question 3: What transformations are applied to the `email` column?

**Answer:**

**Transformation Chain:**
1. **Source:** `source_layer.customers_raw.email` (raw, may have mixed case/spaces)
2. **Staging:** `stg_customers.email` → `LOWER(TRIM(email))` (standardized to lowercase, trimmed)
3. **Intermediate:** `int_customer_orders.email` → Pass-through (no change)
4. **Analytics:** `customer_order_summary.email` → Pass-through (no change)

**Transformations Applied:**
- `TRIM()` - Removes leading/trailing whitespace
- `LOWER()` - Converts to lowercase
- Applied once at staging, then preserved through pipeline

---

### Question 4: Which source columns contribute to `customer_segment`?

**Answer:**

`customer_segment` is calculated as:
```sql
CASE
  WHEN total_spent >= 1000 THEN 'VIP'
  WHEN total_spent >= 500 THEN 'HIGH_VALUE'
  WHEN total_spent >= 100 THEN 'MEDIUM_VALUE'
  ELSE 'LOW_VALUE'
END
```

**Source Columns:**
- `total_spent` (derived from `order_amount`)
- `order_amount` from `source_layer.orders_raw.order_amount`
- `order_status` from `source_layer.orders_raw.order_status` (used in `total_spent` calculation via `is_completed`)

**Indirect Contribution:**
- `order_date` (affects which orders are included in the aggregation)
- `customer_id` (groups the aggregation)

---

### Question 5: If I change `first_name` in the source, which columns are affected?

**Impact Analysis:**

**Directly Affected:**
1. `stg_customers.first_name` - Direct transformation
2. `stg_customers.full_name` - Uses first_name in concatenation
3. `int_customer_orders.customer_name` - Derived from full_name
4. `customer_order_summary.customer_name` - Uses customer_name

**Not Affected:**
- `customer_order_summary.email`
- `customer_order_summary.total_spent`
- `customer_order_summary.customer_segment`
- All product-related models

**Affected Models (for rebuild):**
- `stg_customers`
- `int_customer_orders`
- `customer_order_summary`

---

## Using dbt Docs for Column Lineage

### Step-by-Step:

1. **Generate docs:**
   ```bash
   dbt docs generate
   dbt docs serve
   ```

2. **Navigate to a model:**
   - Click on `customer_order_summary` in the left sidebar

3. **View columns:**
   - Click on "Columns" tab
   - You'll see all columns with their descriptions

4. **Click on a column:**
   - Click on `customer_name`
   - See column details and dependencies

5. **Trace upstream:**
   - The column view shows upstream dependencies
   - Click on upstream columns to trace further back

6. **See transformations:**
   - Column descriptions show transformations
   - YAML documentation provides additional context

---

## Programmatic Column Lineage Query

Run the analysis query:

```bash
dbt compile --select column_lineage_query
```

This generates SQL in `target/compiled/` that you can execute in Snowflake to see column mappings.

---

## Best Practices for Column-Level Lineage

1. **Document columns in YAML:**
   - Add descriptions to all columns
   - Note transformations in descriptions
   - Reference source columns

2. **Use descriptive column names:**
   - `full_name` clearly indicates it's derived from first + last
   - `total_spent` indicates it's an aggregation

3. **Keep transformations visible:**
   - Use CTEs to show transformation steps
   - Add comments explaining complex calculations

4. **Document in model descriptions:**
   - Explain column derivations
   - Note any business rules applied

---

## Tools for Column-Level Lineage

1. **dbt Docs** (built-in) - Visual column lineage in web interface
2. **manifest.json** - Programmatic access to column metadata
3. **dbt-codegen** - Generate column documentation
4. **Snowflake ACCESS_HISTORY** - Runtime column access tracking (if enabled)
5. **Third-party tools:**
   - DataHub
   - Monte Carlo
   - dbt Lineage (community package)
   - Select Star

---

## Example: Complete Column Mapping Table

| Target Column | Source Column | Transformation | Layer |
|--------------|---------------|----------------|-------|
| `stg_customers.first_name` | `customers_raw.first_name` | UPPER(TRIM(...)) | Staging |
| `stg_customers.full_name` | `stg_customers.first_name` + `last_name` | Concatenation | Staging |
| `int_customer_orders.customer_name` | `stg_customers.full_name` | Alias | Intermediate |
| `customer_order_summary.total_spent` | `int_customer_orders.order_amount` | SUM with CASE | Analytics |
| `customer_order_summary.email` | `customers_raw.email` | LOWER(TRIM(...)) | Staging → Analytics |
