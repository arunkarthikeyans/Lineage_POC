"""
Column-Level Lineage Query Script

This script parses dbt's manifest.json to extract column-level lineage information.
Usage: python scripts/query_column_lineage.py [model_name] [column_name]
"""

import json
import sys
import os
from pathlib import Path

def load_manifest():
    """Load the dbt manifest.json file"""
    manifest_path = Path(__file__).parent.parent / "target" / "manifest.json"
    
    if not manifest_path.exists():
        print(f"Error: manifest.json not found at {manifest_path}")
        print("Please run 'dbt compile' or 'dbt docs generate' first.")
        sys.exit(1)
    
    with open(manifest_path, 'r') as f:
        return json.load(f)

def get_model_columns(manifest, model_name):
    """Get column information for a model"""
    model_key = f"model.snowflake_lineage_poc.{model_name}"
    
    if model_key not in manifest.get('nodes', {}):
        print(f"Error: Model '{model_name}' not found in manifest")
        return None
    
    model = manifest['nodes'][model_key]
    return model.get('columns', {})

def trace_column_lineage(manifest, model_name, column_name):
    """Trace a column back to its sources"""
    print(f"\n{'='*80}")
    print(f"Column Lineage: {model_name}.{column_name}")
    print(f"{'='*80}\n")
    
    # Get the model SQL to parse (simplified approach)
    model_key = f"model.snowflake_lineage_poc.{model_name}"
    
    if model_key not in manifest.get('nodes', {}):
        print(f"Model '{model_name}' not found")
        return
    
    model = manifest['nodes'][model_key]
    
    # Get columns
    columns = model.get('columns', {})
    if column_name not in columns:
        print(f"Column '{column_name}' not found in model '{model_name}'")
        print(f"\nAvailable columns: {', '.join(columns.keys())}")
        return
    
    column_info = columns[column_name]
    print(f"Column: {column_name}")
    print(f"Description: {column_info.get('description', 'No description')}")
    print(f"Data Type: {column_info.get('data_type', 'Unknown')}")
    
    # Get dependencies
    depends_on = model.get('depends_on', {}).get('nodes', [])
    print(f"\nUpstream Models: {', '.join([n.split('.')[-1] for n in depends_on if 'model' in n])}")
    
    # Try to find column in upstream models
    print("\nSuggested Column Lineage Path:")
    print("(Note: This requires SQL parsing. For accurate lineage, use dbt docs interface)")
    
    # Common mappings based on our project structure
    lineage_map = {
        ('customer_order_summary', 'customer_name'): [
            ('int_customer_orders', 'customer_name'),
            ('stg_customers', 'full_name'),
            ('source_layer.customers_raw', 'first_name + last_name')
        ],
        ('customer_order_summary', 'total_spent'): [
            ('int_customer_orders', 'order_amount (aggregated)'),
            ('stg_orders', 'order_amount'),
            ('source_layer.orders_raw', 'order_amount')
        ],
        ('customer_revenue_fact', 'customer_name'): [
            ('stg_customers', 'full_name'),
            ('source_layer.customers_raw', 'first_name + last_name')
        ],
        ('customer_revenue_fact', 'line_total'): [
            ('stg_order_items', 'line_total'),
            ('source_layer.order_items_raw', 'quantity * unit_price')
        ]
    }
    
    key = (model_name, column_name)
    if key in lineage_map:
        for i, (upstream_model, upstream_column) in enumerate(lineage_map[key], 1):
            print(f"  {i}. {upstream_model}.{upstream_column}")
    else:
        print("  (Custom mapping not available. Check SQL code or dbt docs)")

def list_all_columns(manifest, model_name):
    """List all columns in a model"""
    columns = get_model_columns(manifest, model_name)
    
    if columns is None:
        return
    
    print(f"\nColumns in {model_name}:")
    print(f"{'-'*80}")
    for col_name, col_info in columns.items():
        desc = col_info.get('description', 'No description')
        data_type = col_info.get('data_type', 'Unknown')
        print(f"  • {col_name:<30} ({data_type:<15}) - {desc}")

def main():
    manifest = load_manifest()
    
    if len(sys.argv) == 1:
        print("Column-Level Lineage Query Tool")
        print("\nUsage:")
        print("  python scripts/query_column_lineage.py <model_name> <column_name>")
        print("  python scripts/query_column_lineage.py <model_name> --list")
        print("\nExamples:")
        print("  python scripts/query_column_lineage.py customer_order_summary customer_name")
        print("  python scripts/query_column_lineage.py stg_customers --list")
        sys.exit(0)
    
    model_name = sys.argv[1]
    
    if len(sys.argv) == 3 and sys.argv[2] == '--list':
        list_all_columns(manifest, model_name)
    elif len(sys.argv) == 3:
        column_name = sys.argv[2]
        trace_column_lineage(manifest, model_name, column_name)
    else:
        print("Error: Invalid arguments")
        print("Use --help or run without arguments for usage information")

if __name__ == "__main__":
    main()
