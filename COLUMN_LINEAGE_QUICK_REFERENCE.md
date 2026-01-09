# Column-Level Lineage Quick Reference

## How to Answer Column-Level Questions

Your dbt project supports column-level lineage tracking through multiple methods. Here's how to answer common questions:

## Quick Methods

### 1. **Using dbt Docs (Easiest & Visual)**
```bash
dbt docs generate
dbt docs serve
```
- Click on any model → Click on any column
- See visual column lineage graph
- Trace columns upstream/downstream

### 2. **Reading SQL Code (Manual but Precise)**
- Open the model SQL file
- Trace column references through `ref()` and `source()` calls
- Follow transformations step-by-step

### 3. **Using Python Script**
```bash
python scripts/query_column_lineage.py customer_order_summary customer_name
```

## Real Examples from Your Project

### Example 1: "Where does `customer_name` come from?"

**Path:**
```
source_layer.customers_raw.first_name (UPPER, TRIM)
  ↓
source_layer.customers_raw.last_name (UPPER, TRIM)
  ↓
stg_customers.full_name (CONCAT: first_name || ' ' || last_name)
  ↓
int_customer_orders.customer_name (ALIAS: full_name)
  ↓
customer_order_summary.customer_name (PASS-THROUGH)
```

**Answer:** It's derived from `first_name` + `last_name` in the source, concatenated in staging, aliased in intermediate, and passed through to analytics.

---

### Example 2: "How is `total_spent` calculated?"

**Path:**
```
source_layer.orders_raw.order_amount
  ↓
stg_orders.order_amount
  ↓
int_customer_orders.order_amount
  ↓
customer_order_summary.total_spent (SUM with CASE: only completed orders)
```

**Formula:**
```sql
SUM(CASE WHEN is_completed THEN order_amount ELSE 0 END)
```

**Answer:** Sum of `order_amount` for completed orders only.

---

### Example 3: "What columns create `line_total` in fact table?"

**Path:**
```
source_layer.order_items_raw.quantity
  ↓
source_layer.order_items_raw.unit_price
  ↓
stg_order_items.line_total (quantity * unit_price)
  ↓
customer_revenue_fact.line_total (PASS-THROUGH)
```

**Answer:** Calculated as `quantity * unit_price` at staging level.

---

## Impact Analysis Examples

### "If I change `first_name` in source, what's affected?"

**Affected Columns:**
- ✅ `stg_customers.first_name`
- ✅ `stg_customers.full_name`
- ✅ `int_customer_orders.customer_name`
- ✅ `customer_order_summary.customer_name`
- ✅ `customer_revenue_fact.customer_name`

**Affected Models (need rebuild):**
- `stg_customers`
- `int_customer_orders`
- `customer_order_summary`
- `customer_revenue_fact`

---

## Column Transformation Catalog

| Column | Source | Transformations |
|--------|--------|----------------|
| `stg_customers.first_name` | `customers_raw.first_name` | UPPER(TRIM(...)) |
| `stg_customers.email` | `customers_raw.email` | LOWER(TRIM(...)) |
| `stg_customers.full_name` | `stg_customers.first_name + last_name` | CONCAT with space |
| `stg_orders.is_completed` | `orders_raw.order_status` | CASE WHEN = 'COMPLETED' |
| `stg_order_items.line_total` | `order_items_raw.quantity * unit_price` | Multiplication |
| `customer_order_summary.total_spent` | `int_customer_orders.order_amount` | SUM with CASE filter |
| `customer_revenue_fact.line_pct_of_order` | `stg_order_items.line_total / stg_orders.order_amount` | Division with NULLIF |

---

## See Full Documentation

For detailed guides and more examples:
- **[Column-Level Lineage Guide](docs/COLUMN_LEVEL_LINEAGE.md)** - Complete methods and tools
- **[Column Lineage Examples](docs/COLUMN_LINEAGE_EXAMPLES.md)** - Detailed examples with SQL code
