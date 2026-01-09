"""
Interactive Column-Level Lineage Query Application - FastAPI Version
FastAPI web application for querying dbt catalog and manifest to answer column lineage questions.
"""

import json
from pathlib import Path
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import aiofiles
import re
import traceback

app = FastAPI(
    title="dbt Column-Level Lineage Query API",
    description="Interactive API for querying column-level lineage from dbt catalog and manifest",
    version="1.0.0"
)

# Add CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler for debugging
from fastapi.responses import JSONResponse
from starlette.requests import Request

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler to catch all errors"""
    import traceback as tb
    error_traceback = ''.join(tb.format_exception(type(exc), exc, exc.__traceback__))
    error_detail = {
        "error": str(exc),
        "type": type(exc).__name__,
        "path": str(request.url.path),
        "traceback": error_traceback
    }
    print(f"ERROR: {error_detail}")
    return JSONResponse(
        status_code=500,
        content=error_detail
    )

# Paths to dbt artifacts
PROJECT_ROOT = Path(__file__).parent
MANIFEST_PATH = PROJECT_ROOT / "target" / "manifest.json"
CATALOG_PATH = PROJECT_ROOT / "target" / "catalog.json"

# Pydantic models for request/response validation
class LineageRequest(BaseModel):
    model: str
    column: str

class QuestionRequest(BaseModel):
    question: str

class LineageResponse(BaseModel):
    success: bool
    lineage: Optional[Dict[str, Any]] = None
    message: Optional[str] = None

class StatusResponse(BaseModel):
    manifest_exists: bool
    catalog_exists: bool
    manifest_path: str
    catalog_path: str
    ready: bool

# In-memory cache for manifest and catalog
_manifest_cache: Optional[Dict] = None
_catalog_cache: Optional[Dict] = None

async def load_manifest() -> Optional[Dict]:
    """Load dbt manifest.json with caching"""
    global _manifest_cache
    if _manifest_cache is not None:
        return _manifest_cache
    
    if not MANIFEST_PATH.exists():
        return None
    
    try:
        async with aiofiles.open(MANIFEST_PATH, 'r', encoding='utf-8') as f:
            content = await f.read()
            _manifest_cache = json.loads(content)
            return _manifest_cache
    except Exception as e:
        print(f"Error loading manifest: {e}")
        return None

async def load_catalog() -> Optional[Dict]:
    """Load dbt catalog.json with caching"""
    global _catalog_cache
    if _catalog_cache is not None:
        return _catalog_cache
    
    if not CATALOG_PATH.exists():
        return None
    
    try:
        async with aiofiles.open(CATALOG_PATH, 'r', encoding='utf-8') as f:
            content = await f.read()
            _catalog_cache = json.loads(content)
            return _catalog_cache
    except Exception as e:
        print(f"Error loading catalog: {e}")
        return None

def get_all_models(manifest: Dict) -> List[Dict[str, str]]:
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

def get_model_columns(manifest: Dict, catalog: Dict, model_name: str) -> Dict[str, Dict]:
    """Get columns for a specific model - combines manifest (docs) and catalog (schema)"""
    model_key = f"model.snowflake_lineage_poc.{model_name}"
    
    columns_info = {}
    
    # Step 1: Get from manifest (documentation and YAML definitions)
    if manifest and model_key in manifest.get('nodes', {}):
        node = manifest['nodes'][model_key]
        manifest_columns = node.get('columns', {})
        # Copy manifest column info (descriptions, tests, etc.)
        for col_name, col_info in manifest_columns.items():
            columns_info[col_name] = col_info.copy() if isinstance(col_info, dict) else {}
    
    # Step 2: Get from catalog (actual database schema - real data types)
    if catalog and model_key in catalog.get('nodes', {}):
        catalog_node = catalog['nodes'][model_key]
        catalog_columns = catalog_node.get('columns', {})
        
        for col_name, col_data in catalog_columns.items():
            # Normalize column name (catalog might have different case)
            col_name_normalized = col_name.lower()
            
            # If column exists in manifest, update with catalog info
            if col_name in columns_info or col_name_normalized in columns_info:
                target_name = col_name if col_name in columns_info else col_name_normalized
                if target_name not in columns_info:
                    columns_info[target_name] = {}
                columns_info[target_name]['data_type'] = col_data.get('type', 'Unknown')
                columns_info[target_name]['index'] = col_data.get('index', 0)
                columns_info[target_name]['catalog_name'] = col_name  # Original case from DB
            else:
                # Column exists in DB but not documented in manifest
                columns_info[col_name] = {
                    'data_type': col_data.get('type', 'Unknown'),
                    'index': col_data.get('index', 0),
                    'catalog_name': col_name,
                    'description': 'Column exists in database but not documented in manifest'
                }
    
    # If no catalog but manifest exists, add placeholder for data_type
    if catalog is None and columns_info:
        for col_name in columns_info:
            if 'data_type' not in columns_info[col_name]:
                columns_info[col_name]['data_type'] = 'Unknown (catalog not available)'
    
    return columns_info

def trace_column_lineage(manifest: Dict, catalog: Dict, model_name: str, column_name: str) -> Optional[Dict]:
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
    
    # Find dependencies
    depends_on = node.get('depends_on', {}).get('nodes', [])
    upstream_models = [n.split('.')[-1] for n in depends_on if 'model' in n or 'source' in n]
    
    # Column lineage mapping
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

def answer_question(manifest: Dict, catalog: Dict, question: str) -> List[Dict]:
    """Process natural language question and provide answer"""
    question_lower = question.lower()
    answers = []
    
    # Pattern matching for common question types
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
    
    if 'list' in question_lower and 'model' in question_lower:
        models = get_all_models(manifest)
        answers.append({
            'type': 'model_list',
            'question': "List all models",
            'answer': {'models': models}
        })
    
    if not answers:
        answers.append({
            'type': 'general',
            'question': question,
            'answer': {
                'message': "I understand you're asking about column lineage. Try questions like: 'Where does customer_name in customer_order_summary come from?' or 'What columns are in stg_customers?'"
            }
        })
    
    return answers

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main HTML interface"""
    html_file = PROJECT_ROOT / "templates" / "index.html"
    try:
        if html_file.exists():
            async with aiofiles.open(html_file, 'r', encoding='utf-8') as f:
                content = await f.read()
                return HTMLResponse(content=content, media_type="text/html; charset=utf-8")
        return HTMLResponse(
            content=f"<h1>dbt Lineage Query API</h1><p>Visit <a href='/docs'>/docs</a> for API documentation</p><p>Template file not found at: {html_file}</p>",
            media_type="text/html; charset=utf-8"
        )
    except Exception as e:
        error_msg = f"<h1>Error Loading Template</h1><p>Error: {str(e)}</p><p>File path: {html_file}</p><pre>{traceback.format_exc()}</pre>"
        return HTMLResponse(content=error_msg, status_code=500, media_type="text/html; charset=utf-8")

@app.get("/api/status", response_model=StatusResponse)
async def api_status():
    """Check if manifest and catalog files exist"""
    manifest_exists = MANIFEST_PATH.exists()
    catalog_exists = CATALOG_PATH.exists()
    
    return StatusResponse(
        manifest_exists=manifest_exists,
        catalog_exists=catalog_exists,
        manifest_path=str(MANIFEST_PATH),
        catalog_path=str(CATALOG_PATH),
        ready=manifest_exists
    )

@app.get("/api/models")
async def api_models():
    """API endpoint to get all models"""
    try:
        manifest = await load_manifest()
        models = get_all_models(manifest)
        return {'models': models}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading models: {str(e)}\n{traceback.format_exc()}")

@app.get("/api/model/{model_name}/columns")
async def api_model_columns(model_name: str):
    """API endpoint to get columns for a model"""
    manifest = await load_manifest()
    catalog = await load_catalog()
    columns = get_model_columns(manifest, catalog, model_name)
    return {
        'model': model_name,
        'columns': [{'name': k, **v} for k, v in columns.items()]
    }

@app.post("/api/lineage", response_model=LineageResponse)
async def api_lineage(request: LineageRequest):
    """API endpoint to trace column lineage"""
    try:
        manifest = await load_manifest()
        catalog = await load_catalog()
        
        lineage = trace_column_lineage(manifest, catalog, request.model, request.column)
        
        if lineage:
            return LineageResponse(success=True, lineage=lineage)
        else:
            return LineageResponse(
                success=False,
                message=f"Column {request.column} not found in model {request.model}"
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error tracing lineage: {str(e)}\n{traceback.format_exc()}")

@app.post("/api/question")
async def api_question(request: QuestionRequest):
    """API endpoint to answer natural language questions"""
    try:
        manifest = await load_manifest()
        catalog = await load_catalog()
        
        answers = answer_question(manifest, catalog, request.question)
        
        return {
            'success': True,
            'answers': answers
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}\n{traceback.format_exc()}")

if __name__ == '__main__':
    import uvicorn
    print("=" * 60)
    print("Starting FastAPI Column-Level Lineage Query Tool")
    print("=" * 60)
    print("\nAPI Documentation available at: http://localhost:8000/docs")
    print("Interactive UI available at: http://localhost:8000")
    print("\nPress Ctrl+C to stop the server\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
