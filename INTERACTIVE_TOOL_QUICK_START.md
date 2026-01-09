# Interactive Lineage Query Tool - Quick Start

## 🚀 Start in 3 Steps

### Step 1: Install FastAPI Dependencies
```bash
pip install fastapi uvicorn[standard] aiofiles python-multipart
```
Or install all requirements:
```bash
pip install -r requirements.txt
```

### Step 2: Generate dbt Artifacts
```bash
dbt docs generate
```

### Step 3: Start the Application

**Windows PowerShell:**
```powershell
.\start_app.ps1
```

**Windows CMD:**
```cmd
start_app.bat
```

**Or directly:**
```bash
python app.py
```

### Step 4: Open Browser
Navigate to: **http://localhost:8000**

**Bonus:** Check out the automatic API documentation at: **http://localhost:8000/docs**

## 💡 Usage Tips

### Ask Natural Language Questions:
- "Where does customer_name in customer_order_summary come from?"
- "What columns are in stg_customers?"
- "How is total_spent calculated?"
- "List all models"

### Or Use the Selectors:
1. Select a model from dropdown
2. Select a column
3. Click "Trace Lineage"

## 📋 Example Questions

Try these example questions (click them in the interface):

1. **Column Lineage:**
   - "Where does customer_name in customer_order_summary come from?"
   - "Where does total_spent in customer_order_summary come from?"

2. **Column Discovery:**
   - "What columns are in stg_customers?"
   - "What columns are in customer_revenue_fact?"

3. **Model Discovery:**
   - "List all models"
   - "Show me all staging models"

4. **Calculations:**
   - "How is total_spent calculated?"
   - "How is customer_segment derived?"

## ⚠️ Troubleshooting

**"Manifest not found"**
- Run: `dbt docs generate`

**"Module 'fastapi' not found"**
- Run: `pip install fastapi uvicorn[standard] aiofiles python-multipart`

**Port 8000 already in use**
- Edit `app.py` and change the port in the uvicorn.run() call:
  ```python
  uvicorn.run(app, host="0.0.0.0", port=8001, reload=True)  # Use different port
  ```

**Server won't start**
- Check Python version: `python --version` (needs 3.7+)
- Check Flask installation: `python -c "import flask"`

## 📖 Full Documentation

See [Interactive Query Tool Guide](docs/INTERACTIVE_QUERY_TOOL.md) for:
- API endpoints
- Customization options
- Advanced usage
- Production deployment

## 🎯 Next Steps

1. Try asking different questions
2. Explore the column lineage paths
3. Use the API endpoints programmatically
4. Customize the question patterns for your needs
