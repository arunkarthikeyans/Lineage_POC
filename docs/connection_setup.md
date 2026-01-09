# Snowflake Connection Configuration Guide

This guide explains how to configure the Snowflake connection for the dbt Lineage POC project.

## Connection Methods

The updated `profiles.yml` supports multiple authentication methods:

### Method 1: Username/Password (Default)

This is the simplest method and is currently configured by default.

**Required Environment Variables:**
```bash
SNOWFLAKE_ACCOUNT=your_account_identifier
SNOWFLAKE_USER=your_username
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_ROLE=ACCOUNTADMIN  # Optional, defaults to ACCOUNTADMIN
SNOWFLAKE_WAREHOUSE=COMPUTE_WH  # Optional, defaults to COMPUTE_WH
SNOWFLAKE_DATABASE=LINEAGE_POC_DB  # Optional, defaults to LINEAGE_POC_DB
```

**Account Identifier Format:**
- **AWS**: `xy12345` (just the identifier)
- **Azure**: `xy12345.east-us-2.azure`
- **GCP**: `xy12345.us-central1.gcp`

### Method 2: Key Pair Authentication (More Secure)

To use key pair authentication, you need to:

1. **Generate a key pair:**
   ```bash
   # Generate private key
   openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out rsa_key.p8 -nocrypt
   
   # Generate public key
   openssl rsa -in rsa_key.p8 -pubout -out rsa_key.pub
   ```

2. **Set up the public key in Snowflake:**
   ```sql
   ALTER USER your_username SET RSA_PUBLIC_KEY='MIIBIjANBgkqhkiG9w0BAQ...';
   ```

3. **Update profiles.yml** - Uncomment the key pair section and comment out password:
   ```yaml
   user: "{{ env_var('SNOWFLAKE_USER') }}"
   private_key_path: "{{ env_var('SNOWFLAKE_PRIVATE_KEY_PATH') }}"
   private_key_passphrase: "{{ env_var('SNOWFLAKE_PRIVATE_KEY_PASSPHRASE', '') }}"
   ```

4. **Set environment variables:**
   ```bash
   SNOWFLAKE_PRIVATE_KEY_PATH=/path/to/rsa_key.p8
   SNOWFLAKE_PRIVATE_KEY_PASSPHRASE=your_passphrase  # Optional if key is unencrypted
   ```

### Method 3: SSO/External Browser Authentication

For organizations using SSO or OAuth:

1. **Update profiles.yml** - Uncomment the authenticator section:
   ```yaml
   user: "{{ env_var('SNOWFLAKE_USER') }}"
   authenticator: externalbrowser  # or 'sso' for SSO
   ```

2. **No password required** - Authentication happens via browser

## Environment-Specific Configuration

The updated configuration includes three environments:

### Development (dev)
- **Target**: `dev` (default)
- **Schema**: `dbt_dev`
- **Threads**: 4
- **Session Keep-Alive**: False

### Staging
- **Target**: `staging`
- **Schema**: `dbt_staging`
- **Threads**: 4
- **Use**: `dbt run --target staging`

### Production (prod)
- **Target**: `prod`
- **Schema**: `dbt_prod`
- **Threads**: 8
- **Session Keep-Alive**: True
- **Use**: `dbt run --target prod`

## Environment Variables Setup

### Windows PowerShell
```powershell
# Required variables
$env:SNOWFLAKE_ACCOUNT = "xy12345"
$env:SNOWFLAKE_USER = "your_username"
$env:SNOWFLAKE_PASSWORD = "your_password"

# Optional variables with defaults
$env:SNOWFLAKE_ROLE = "ACCOUNTADMIN"
$env:SNOWFLAKE_WAREHOUSE = "COMPUTE_WH"
$env:SNOWFLAKE_DATABASE = "LINEAGE_POC_DB"

# Environment-specific (optional)
$env:SNOWFLAKE_ROLE_STAGING = "DBT_STAGING_ROLE"
$env:SNOWFLAKE_WAREHOUSE_STAGING = "STAGING_WH"
$env:SNOWFLAKE_ROLE_PROD = "DBT_PROD_ROLE"
$env:SNOWFLAKE_WAREHOUSE_PROD = "PROD_WH"
```

### Windows CMD
```cmd
set SNOWFLAKE_ACCOUNT=xy12345
set SNOWFLAKE_USER=your_username
set SNOWFLAKE_PASSWORD=your_password
set SNOWFLAKE_ROLE=ACCOUNTADMIN
set SNOWFLAKE_WAREHOUSE=COMPUTE_WH
set SNOWFLAKE_DATABASE=LINEAGE_POC_DB
```

### Linux/macOS
```bash
export SNOWFLAKE_ACCOUNT="xy12345"
export SNOWFLAKE_USER="your_username"
export SNOWFLAKE_PASSWORD="your_password"
export SNOWFLAKE_ROLE="ACCOUNTADMIN"
export SNOWFLAKE_WAREHOUSE="COMPUTE_WH"
export SNOWFLAKE_DATABASE="LINEAGE_POC_DB"
```

### Using .env File (Recommended)

Create a `.env` file in the project root (already in .gitignore):

```bash
SNOWFLAKE_ACCOUNT=xy12345
SNOWFLAKE_USER=your_username
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_ROLE=ACCOUNTADMIN
SNOWFLAKE_WAREHOUSE=COMPUTE_WH
SNOWFLAKE_DATABASE=LINEAGE_POC_DB
```

Then load it:
```bash
# PowerShell
Get-Content .env | ForEach-Object { $name, $value = $_.split('='); Set-Item -Path "env:$name" -Value $value }

# Bash
export $(cat .env | xargs)
```

## Advanced Configuration Options

### Connection Timeout
```yaml
connect_timeout: 10  # seconds
```

### Retry Settings
```yaml
retry_on_database_errors: true
retry_all: false
```

### Session Keep-Alive
```yaml
client_session_keep_alive: True
client_session_keep_alive_heartbeat_frequency: 3600  # seconds
```

### Proxy Configuration (if behind corporate proxy)
Uncomment and configure:
```yaml
proxy_host: "{{ env_var('SNOWFLAKE_PROXY_HOST', '') }}"
proxy_port: "{{ env_var('SNOWFLAKE_PROXY_PORT', '') }}"
proxy_user: "{{ env_var('SNOWFLAKE_PROXY_USER', '') }}"
proxy_password: "{{ env_var('SNOWFLAKE_PROXY_PASSWORD', '') }}"
```

## Testing the Connection

1. **Test connection:**
   ```bash
   dbt debug
   ```

2. **Test with specific target:**
   ```bash
   dbt debug --target staging
   dbt debug --target prod
   ```

3. **Expected output:**
   ```
   Connection test: [OK connection ok]
   ```

## Troubleshooting

### Connection Errors

**Error: "Could not connect to Snowflake"**
- Verify account identifier format
- Check network connectivity
- Verify firewall rules allow Snowflake IPs

**Error: "Authentication failed"**
- Verify username and password
- Check if account is locked
- Verify role has necessary permissions

**Error: "Database does not exist"**
- Create the database in Snowflake
- Verify database name in environment variable
- Check if you have USE DATABASE permission

### Performance Issues

**Slow queries:**
- Increase `threads` (but don't exceed warehouse size)
- Use appropriate warehouse size
- Enable `client_session_keep_alive` for production

**Connection timeouts:**
- Increase `connect_timeout` value
- Check network stability
- Verify warehouse is not suspended

## Security Best Practices

1. **Never commit `profiles.yml` with real credentials**
2. **Use environment variables** for all sensitive data
3. **Use key pair authentication** for production
4. **Rotate credentials regularly**
5. **Use least-privilege roles** (not ACCOUNTADMIN)
6. **Store credentials in secure vaults** (AWS Secrets Manager, Azure Key Vault, etc.)

## Next Steps

After configuring the connection:
1. Run `dbt debug` to verify connection
2. Run `dbt deps` to install packages
3. Run `dbt run` to build models
4. Run `dbt test` to validate data quality
