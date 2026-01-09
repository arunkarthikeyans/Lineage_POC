# PowerShell script to start the interactive lineage query application (FastAPI)
# Usage: .\start_app.ps1

Write-Host "=" * 60
Write-Host "Starting dbt Column-Level Lineage Query Tool (FastAPI)" -ForegroundColor Cyan
Write-Host "=" * 60
Write-Host ""

# Check if FastAPI dependencies are installed
Write-Host "Checking dependencies..." -ForegroundColor Yellow
try {
    python -c "import fastapi" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "FastAPI not found. Installing..." -ForegroundColor Yellow
        pip install fastapi uvicorn[standard] aiofiles python-multipart
    } else {
        python -c "import uvicorn" 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "Installing missing dependencies..." -ForegroundColor Yellow
            pip install uvicorn[standard] aiofiles python-multipart
        }
    }
} catch {
    Write-Host "Installing FastAPI dependencies..." -ForegroundColor Yellow
    pip install fastapi uvicorn[standard] aiofiles python-multipart
}

# Check if manifest exists
$manifestPath = "target\manifest.json"
if (-not (Test-Path $manifestPath)) {
    Write-Host ""
    Write-Host "WARNING: manifest.json not found!" -ForegroundColor Red
    Write-Host "Please run 'dbt docs generate' first to create the manifest." -ForegroundColor Yellow
    Write-Host ""
    $continue = Read-Host "Do you want to generate it now? (y/n)"
    if ($continue -eq 'y' -or $continue -eq 'Y') {
        Write-Host "Generating manifest..." -ForegroundColor Green
        dbt docs generate
    } else {
        Write-Host "Cannot start application without manifest.json" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "Starting FastAPI application..." -ForegroundColor Green
Write-Host ""
Write-Host "The application will be available at:" -ForegroundColor Cyan
Write-Host "  http://localhost:8000" -ForegroundColor White
Write-Host ""
Write-Host "API Documentation (Swagger UI):" -ForegroundColor Cyan
Write-Host "  http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start the FastAPI app
python app.py
