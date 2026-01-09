@echo off
echo ============================================================
echo Starting dbt Column-Level Lineage Query Tool (FastAPI)
echo ============================================================
echo.

REM Check if manifest exists
if not exist "target\manifest.json" (
    echo WARNING: manifest.json not found!
    echo Please run 'dbt docs generate' first to create the manifest.
    echo.
    set /p continue="Do you want to generate it now? (y/n): "
    if /i "%continue%"=="y" (
        echo Generating manifest...
        dbt docs generate
    ) else (
        echo Cannot start application without manifest.json
        exit /b 1
    )
)

echo.
echo Starting FastAPI application...
echo.
echo The application will be available at:
echo   http://localhost:8000
echo.
echo API Documentation (Swagger UI):
echo   http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start the FastAPI app
python app.py
