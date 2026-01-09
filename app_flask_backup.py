"""
Interactive Column-Level Lineage Query Application
Flask web application for querying dbt catalog and manifest to answer column lineage questions.
"""

import json
import os
from pathlib import Path
from flask import Flask, render_template, request, jsonify
import re

app = Flask(__name__)

# Paths to dbt artifacts
PROJECT_ROOT = Path(__file__).parent
MANIFEST_PATH = PROJECT_ROOT / "target" / "manifest.json"
CATALOG_PATH = PROJECT_ROOT / "target" / "catalog.json"

def load_manifest():
    """Load dbt manifest.json"""
    if not MANIFEST_PATH.exists():
        return None
    with open(MANIFEST_PATH, 'r') as f:
        return json.load(f)

def load_catalog():
    """Load dbt catalog.json"""
    if not CATALOG_PATH.exists():
        return None
    with open(CATALOG_PATH, 'r') as f:
        return json.load(f)

def get_all_models(manifest):
    """Get list of all models"""
    if not manifest:
        return []
    
    models = []
    for node_key, node in manifest.get('nodes', {}).items():
        if node_key.startswith('model.'):
            model_name = node_key.split('.')[-1]
            models.append({
                'name': model_name,
                'full_name': node_key,
                'description': node.get('description', ''),
                'resource_type': node.get('resource_type', 'model')
            })
    return sorted(models, key=lambda x: x['name'])

def get_model_columns(manifest, catalog, model_name):
    """Get columns for a specific model"""
    model_key = f"model.snowflake_lineage_poc.{model_name}"
    
    columns_info = {}
    
    # Get from manifest (documentation)
    if manifest and model_key in manifest.get('nodes', {}):
        node = manifest['nodes'][model_key]
        columns_info = node.get('columns', {})
    
    # Get from catalog (actual schema)
    if catalog and model_key in catalog.get('nodes', {}):
        catalog_node = catalog['nodes'][model_key]
        for col_name, col_data in catalog_node.get('columns', {}).items():
            if col_name not in columns_info:
                columns_info[col_name] = {}
            columns_info[col_name]['data_type'] = col_data.get('type', 'Unknown')
            columns_info[col_name]['index'] = col_data.get('index', 0)
    
    return columns_info

def find_column_in_sql(sql_content, column_name):
    """Find how a column is referenced in SQL"""
    # Simple pattern matching - can be enhanced
    patterns = [
        rf'\b{re.escape(column_name)}\s+as\s+(\w+)',  # Column aliased
        rf'\b(\w+)\s+as\s+{re.escape(column_name)}',  # Column is alias
        rf'\b{re.escape(column_name)}\s*[,\n]',       # Direct column reference
    ]
    
    matches = []
    for pattern in patterns:
        for match in re.finditer(pattern, sql_content, re.IGNORECASE):
            matches.append(match.group(0))
    
    return matches

def trace_column_lineage(manifest, catalog, model_name, column_name):
    """Trace a column back to its sources"""
    if not manifest:
        return None
    
    model_key = f"model.snowflake_lineage_poc.{model_name}"
    
    if model_key not in manifest.get('nodes', {}):
        return None
    
    node = manifest['nodes'][model_key]
    columns = node.get('columns', {})
    
    if column_name not in columns:
        return None
    
    column_info = columns[column_name]
    
    # Get SQL to parse
    compiled_sql = node.get('compiled_sql', '') or node.get('raw_sql', '')
    
    # Find dependencies
    depends_on = node.get('depends_on', {}).get('nodes', [])
    upstream_models = [n.split('.')[-1] for n in depends_on if 'model' in n or 'source' in n]
    
    # Column lineage mapping (based on project structure)
    lineage_info = {
        'column': column_name,
        'model': model_name,
        'description': column_info.get('description', 'No description'),
        'data_type': column_info.get('data_type', 'Unknown'),
        'upstream_models': upstream_models,
        'transformations': [],
        'source_path': []
    }
    
    # Common transformations mapping
    transformation_hints = {
        'customer_name': {
            'upstream': ['int_customer_orders', 'stg_customers'],
            'transformation': 'Derived from full_name (which is first_name || last_name)',
            'source': 'source_layer.customers_raw.first_name + last_name'
        },
        'total_spent': {
            'upstream': ['int_customer_orders'],
            'transformation': 'SUM(CASE WHEN is_completed THEN order_amount ELSE 0 END)',
            'source': 'source_layer.orders_raw.order_amount'
        },
        'email': {
            'upstream': ['stg_customers'],
            'transformation': 'LOWER(TRIM(email))',
            'source': 'source_layer.customers_raw.email'
        },
        'full_name': {
            'upstream': ['stg_customers'],
            'transformation': 'UPPER(TRIM(first_name)) || \' \' || UPPER(TRIM(last_name))',
            'source': 'source_layer.customers_raw.first_name + last_name'
        }
    }
    
    if column_name.lower() in transformation_hints:
        hint = transformation_hints[column_name.lower()]
        lineage_info['transformations'] = [hint['transformation']]
        lineage_info['source_path'] = hint.get('source', '').split(' → ')
    
    return lineage_info

def answer_question(manifest, catalog, question):
    """Process natural language question and provide answer"""
    question_lower = question.lower()
    
    # Pattern matching for common question types
    answers = []
    
    # "Where does column X in model Y come from?"
    pattern1 = r'where\s+does\s+(\w+)\s+(?:column\s+)?(?:in|from)\s+(\w+)'
    match1 = re.search(pattern1, question_lower)
    if match1:
        column_name, model_name = match1.groups()
        lineage = trace_column_lineage(manifest, catalog, model_name, column_name)
        if lineage:
            answers.append({
                'type': 'column_lineage',
                'question': f"Where does {column_name} in {model_name} come from?",
                'answer': lineage
            })
    
    # "What columns are in model X?"
    pattern2 = r'what\s+columns?\s+(?:are|is)\s+(?:in|from)\s+(\w+)'
    match2 = re.search(pattern2, question_lower)
    if match2:
        model_name = match2.group(1)
        columns = get_model_columns(manifest, catalog, model_name)
        answers.append({
            'type': 'column_list',
            'question': f"What columns are in {model_name}?",
            'answer': {
                'model': model_name,
                'columns': [{'name': k, **v} for k, v in columns.items()]
            }
        })
    
    # "List all models"
    if 'list' in question_lower and 'model' in question_lower:
        models = get_all_models(manifest)
        answers.append({
            'type': 'model_list',
            'question': "List all models",
            'answer': {'models': models}
        })
    
    # "How is column X calculated?"
    pattern3 = r'how\s+(?:is|are)\s+(\w+)\s+(?:calculated|computed|derived)'
    match3 = re.search(pattern3, question_lower)
    if match3:
        column_name = match3.group(1)
        # Try to find in any model (simplified - should search all models)
        answers.append({
            'type': 'calculation',
            'question': f"How is {column_name} calculated?",
            'answer': {
                'message': f"Searching for {column_name} calculation. Please specify the model name for more precise results."
            }
        })
    
    return answers if answers else [{
        'type': 'general',
        'question': question,
        'answer': {
            'message': "I understand you're asking about column lineage. Try questions like: 'Where does customer_name in customer_order_summary come from?' or 'What columns are in stg_customers?'"
        }
    }]

@app.route('/')
def index():
    """Render main interface"""
    return render_template('index.html')

@app.route('/api/models', methods=['GET'])
def api_models():
    """API endpoint to get all models"""
    manifest = load_manifest()
    models = get_all_models(manifest)
    return jsonify({'models': models})

@app.route('/api/model/<model_name>/columns', methods=['GET'])
def api_model_columns(model_name):
    """API endpoint to get columns for a model"""
    manifest = load_manifest()
    catalog = load_catalog()
    columns = get_model_columns(manifest, catalog, model_name)
    return jsonify({
        'model': model_name,
        'columns': [{'name': k, **v} for k, v in columns.items()]
    })

@app.route('/api/lineage', methods=['POST'])
def api_lineage():
    """API endpoint to trace column lineage"""
    data = request.json
    model_name = data.get('model')
    column_name = data.get('column')
    
    manifest = load_manifest()
    catalog = load_catalog()
    
    lineage = trace_column_lineage(manifest, catalog, model_name, column_name)
    
    if lineage:
        return jsonify({'success': True, 'lineage': lineage})
    else:
        return jsonify({
            'success': False,
            'message': f"Column {column_name} not found in model {model_name}"
        })

@app.route('/api/question', methods=['POST'])
def api_question():
    """API endpoint to answer natural language questions"""
    data = request.json
    question = data.get('question', '')
    
    manifest = load_manifest()
    catalog = load_catalog()
    
    answers = answer_question(manifest, catalog, question)
    
    return jsonify({
        'success': True,
        'answers': answers
    })

@app.route('/api/status', methods=['GET'])
def api_status():
    """Check if manifest and catalog files exist"""
    manifest_exists = MANIFEST_PATH.exists()
    catalog_exists = CATALOG_PATH.exists()
    
    return jsonify({
        'manifest_exists': manifest_exists,
        'catalog_exists': catalog_exists,
        'manifest_path': str(MANIFEST_PATH),
        'catalog_path': str(CATALOG_PATH),
        'ready': manifest_exists  # Only manifest is required
    })

if __name__ == '__main__':
    # Check if manifest exists
    if not MANIFEST_PATH.exists():
        print("WARNING: manifest.json not found. Please run 'dbt compile' or 'dbt docs generate' first.")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
