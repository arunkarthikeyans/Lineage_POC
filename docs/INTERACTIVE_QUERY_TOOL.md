# Interactive Column-Level Lineage Query Tool

A web-based interactive interface for querying column-level lineage from your dbt catalog and manifest.

## Features

- 🔍 **Natural Language Questions** - Ask questions in plain English
- 📊 **Visual Column Lineage** - See column transformations and dependencies
- 🎯 **Model & Column Browser** - Browse models and their columns
- ⚡ **Real-time Answers** - Instant responses from your dbt catalog
- 📱 **Responsive Design** - Works on desktop and mobile

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Generate dbt Artifacts

Make sure you have the manifest and catalog files:

```bash
dbt docs generate
```

This creates:
- `target/manifest.json` - Contains model definitions and dependencies
- `target/catalog.json` - Contains column schemas and metadata

### 3. Start the Web Application

**Using the startup script:**
```bash
.\start_app.ps1    # Windows PowerShell
# or
start_app.bat      # Windows CMD
```

**Or directly:**
```bash
python app.py
```

The application will start on `http://localhost:8000`

### 4. Open in Browser

Open your web browser and navigate to:
```
http://localhost:8000
```

**Bonus - Automatic API Documentation:**
```
http://localhost:8000/docs
```
This provides an interactive Swagger UI where you can explore and test all API endpoints!

## Usage

### Method 1: Natural Language Questions

Type questions in plain English:

**Example Questions:**
- "Where does customer_name in customer_order_summary come from?"
- "What columns are in stg_customers?"
- "How is total_spent calculated?"
- "List all models"

The system will parse your question and provide relevant answers.

### Method 2: Model & Column Selector

1. **Select a Model** from the dropdown
2. **Select a Column** from that model
3. Click **"Trace Lineage"** to see the column's transformation path

## Features in Detail

### Natural Language Processing

The tool recognizes common question patterns:

- **Column Lineage**: "Where does [column] in [model] come from?"
- **Column List**: "What columns are in [model]?"
- **Calculation**: "How is [column] calculated?"
- **Model List**: "List all models"

### Column Lineage Display

When tracing a column, you'll see:

- **Column Description** - From your YAML documentation
- **Data Type** - From the catalog
- **Transformations** - How the column is transformed
- **Source Path** - The path back to source tables
- **Upstream Models** - Models this column depends on

### Example Answers

#### Question: "Where does customer_name in customer_order_summary come from?"

**Answer:**
```
Column: customer_name
Model: customer_order_summary
Description: Full name of customer

Transformations:
→ Derived from full_name (which is first_name || last_name)

Source Path:
→ source_layer.customers_raw.first_name + last_name
→ stg_customers.full_name
→ int_customer_orders.customer_name
→ customer_order_summary.customer_name

Upstream Models: int_customer_orders, stg_customers
```

## API Endpoints

The application provides REST API endpoints:

### GET `/api/status`
Check if manifest and catalog files are available.

**Response:**
```json
{
  "manifest_exists": true,
  "catalog_exists": true,
  "ready": true
}
```

### GET `/api/models`
Get list of all models.

**Response:**
```json
{
  "models": [
    {
      "name": "stg_customers",
      "full_name": "model.snowflake_lineage_poc.stg_customers",
      "description": "Staging model for customers",
      "resource_type": "model"
    }
  ]
}
```

### GET `/api/model/<model_name>/columns`
Get columns for a specific model.

**Response:**
```json
{
  "model": "stg_customers",
  "columns": [
    {
      "name": "customer_id",
      "description": "Business key from source system",
      "data_type": "VARCHAR"
    }
  ]
}
```

### POST `/api/lineage`
Trace column lineage.

**Request:**
```json
{
  "model": "customer_order_summary",
  "column": "customer_name"
}
```

**Response:**
```json
{
  "success": true,
  "lineage": {
    "column": "customer_name",
    "model": "customer_order_summary",
    "description": "Full name of customer",
    "data_type": "VARCHAR",
    "transformations": ["Derived from full_name"],
    "source_path": ["source_layer.customers_raw.first_name + last_name"],
    "upstream_models": ["int_customer_orders", "stg_customers"]
  }
}
```

### POST `/api/question`
Answer natural language questions.

**Request:**
```json
{
  "question": "Where does customer_name in customer_order_summary come from?"
}
```

**Response:**
```json
{
  "success": true,
  "answers": [
    {
      "type": "column_lineage",
      "question": "Where does customer_name in customer_order_summary come from?",
      "answer": { ... }
    }
  ]
}
```

## Customization

### Adding More Question Patterns

Edit `app.py` and add patterns to the `answer_question()` function:

```python
# Add new pattern
pattern_new = r'your\s+pattern\s+here'
match_new = re.search(pattern_new, question_lower)
if match_new:
    # Process and add answer
    answers.append({...})
```

### Enhancing Column Lineage

The `trace_column_lineage()` function can be enhanced to:

- Parse SQL more accurately
- Extract actual transformations from compiled SQL
- Trace through multiple models more deeply
- Show calculated column formulas

### Adding More Transformations

Update the `transformation_hints` dictionary in `trace_column_lineage()`:

```python
transformation_hints = {
    'your_column': {
        'upstream': ['model1', 'model2'],
        'transformation': 'Your transformation description',
        'source': 'source.path.to.column'
    }
}
```

## Troubleshooting

### "Manifest not found" Error

**Solution:**
```bash
dbt docs generate
```

This creates the required `target/manifest.json` file.

### "Column not found" Error

- Verify the model name is correct
- Check that the column exists in the model
- Make sure `dbt docs generate` has been run recently

### Server Won't Start

- Check if port 5000 is already in use
- Try changing the port in `app.py`: `app.run(port=5001)`
- Make sure Flask is installed: `pip install Flask`

### Questions Not Being Recognized

- Try rephrasing your question
- Use the example questions as templates
- Check the browser console for errors
- The pattern matching is basic - complex questions may need custom patterns

## Advanced Usage

### Running in Production

For production use, consider:

1. **Use a Production WSGI Server:**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. **Add Authentication:**
   - Add Flask-Login or similar
   - Protect API endpoints

3. **Cache Results:**
   - Use Redis or Flask-Caching
   - Cache manifest/catalog parsing

4. **Error Handling:**
   - Add better error messages
   - Log errors to file

### Integration with Other Tools

The API endpoints can be integrated with:

- **BI Tools** - Query lineage programmatically
- **Data Catalogs** - Export lineage information
- **CI/CD Pipelines** - Validate lineage in automated tests
- **Documentation Sites** - Embed lineage information

## Next Steps

1. **Enhance SQL Parsing** - Parse actual SQL to extract transformations
2. **Add Graph Visualization** - Visual graph of column dependencies
3. **Export Functionality** - Export lineage as JSON/CSV
4. **Search Functionality** - Search across all columns and models
5. **Impact Analysis** - Show what would break if a column changes

## See Also

- [Column-Level Lineage Guide](COLUMN_LEVEL_LINEAGE.md)
- [Column Lineage Examples](COLUMN_LINEAGE_EXAMPLES.md)
- [Main README](../README.md)
