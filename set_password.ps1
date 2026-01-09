# PowerShell script to set Snowflake password environment variable
# Usage: .\set_password.ps1

# Set the Snowflake password environment variable
$env:SNOWFLAKE_PASSWORD = "Sarunkarthik@1001"

Write-Host "✅ Snowflake password environment variable set successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "You can now run dbt commands:" -ForegroundColor Yellow
Write-Host "  dbt debug    # Test connection"
Write-Host "  dbt run      # Run models"
Write-Host "  dbt test     # Run tests"
Write-Host ""
Write-Host "Note: This environment variable is only valid for the current PowerShell session." -ForegroundColor Cyan
Write-Host "To make it permanent, add it to your PowerShell profile or system environment variables." -ForegroundColor Cyan
