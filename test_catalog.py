"""Test script to examine catalog.json structure"""
import json
from pathlib import Path

catalog_path = Path("target/catalog.json")

if catalog_path.exists():
    with open(catalog_path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    print("=" * 60)
    print("Catalog.json Analysis")
    print("=" * 60)
    
    nodes = catalog.get('nodes', {})
    sources = catalog.get('sources', {})
    
    print(f"\nModels in catalog: {len([k for k in nodes.keys() if 'model.' in k])}")
    print(f"Sources in catalog: {len([k for k in sources.keys() if 'source.' in k])}")
    
    # Check a specific model
    model_key = "model.snowflake_lineage_poc.stg_customers"
    if model_key in nodes:
        node = nodes[model_key]
        columns = node.get('columns', {})
        print(f"\nModel: stg_customers")
        print(f"  Columns: {len(columns)}")
        print(f"  Sample columns:")
        for i, (col_name, col_data) in enumerate(list(columns.items())[:5]):
            col_type = col_data.get('type', 'Unknown')
            col_index = col_data.get('index', -1)
            print(f"    {i+1}. {col_name}: {col_type} (index: {col_index})")
    
    # Check metadata
    if model_key in nodes:
        metadata = nodes[model_key].get('metadata', {})
        print(f"\n  Database: {metadata.get('database')}")
        print(f"  Schema: {metadata.get('schema')}")
        print(f"  Name: {metadata.get('name')}")
        print(f"  Type: {metadata.get('type')}")
    
    print("\n" + "=" * 60)
    print("Catalog is valid and contains schema information!")
    print("=" * 60)
else:
    print("ERROR: catalog.json not found!")
    print("Run: dbt docs generate")
