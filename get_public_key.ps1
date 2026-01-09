# PowerShell script to extract public key content for Snowflake setup
# This removes line breaks and BEGIN/END markers for easy copy-paste into Snowflake SQL

Write-Host "=" * 60
Write-Host "Snowflake Public Key Extractor" -ForegroundColor Cyan
Write-Host "=" * 60
Write-Host ""

$pubKeyPath = "key_gen/rsa_key.pub"

if (Test-Path $pubKeyPath) {
    Write-Host "Reading public key from: $pubKeyPath" -ForegroundColor Green
    Write-Host ""
    
    # Read the public key file
    $pubKeyContent = Get-Content $pubKeyPath -Raw
    
    # Remove BEGIN and END markers
    $pubKeyContent = $pubKeyContent -replace "-----BEGIN PUBLIC KEY-----`r?`n", ""
    $pubKeyContent = $pubKeyContent -replace "-----END PUBLIC KEY-----`r?`n", ""
    
    # Remove all line breaks and whitespace
    $pubKeyContent = $pubKeyContent -replace "`r?`n", ""
    $pubKeyContent = $pubKeyContent.Trim()
    
    Write-Host "SQL Command to run in Snowflake:" -ForegroundColor Yellow
    Write-Host "-" * 60
    Write-Host ""
    Write-Host "ALTER USER sarunkarthik1001 SET RSA_PUBLIC_KEY='$pubKeyContent';" -ForegroundColor White
    Write-Host ""
    Write-Host "-" * 60
    Write-Host ""
    Write-Host "Instructions:" -ForegroundColor Cyan
    Write-Host "1. Copy the SQL command above"
    Write-Host "2. Log in to Snowflake web interface"
    Write-Host "3. Open a SQL worksheet"
    Write-Host "4. Paste and execute the SQL command"
    Write-Host "5. Verify with: DESC USER sarunkarthik1001;"
    Write-Host ""
    
    # Also save to a file for convenience
    $outputFile = "key_gen/public_key_for_snowflake.sql"
    $sqlCommand = "ALTER USER sarunkarthik1001 SET RSA_PUBLIC_KEY='$pubKeyContent';"
    $sqlCommand | Out-File -FilePath $outputFile -Encoding utf8
    
    Write-Host "SQL command also saved to: $outputFile" -ForegroundColor Green
    Write-Host ""
}
else {
    Write-Host "ERROR: Public key file not found at: $pubKeyPath" -ForegroundColor Red
    Write-Host "Please check the file path and try again." -ForegroundColor Red
    exit 1
}
