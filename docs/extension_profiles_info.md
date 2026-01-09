# Extension Profiles Information

## Current Configuration

The `profiles.yml` has been updated with your Snowflake connection details:

- **Account**: `hewvszy-oh78904` (AWS)
- **Database**: `LINEAGE_POC_DB`
- **User**: `sarunkarthik1001`
- **Role**: `ACCOUNTADMIN` (default, configurable via environment variable)
- **Warehouse**: `COMPUTE_WH`
- **Threads**: 4
- **Schema**: `dbt_dev` (configurable via `SNOWFLAKE_SCHEMA` environment variable)

## Available Profiles in Extension

Your global profiles.yml contains three profiles. If you want to use a different one, update the values accordingly:

### Profile 1: `dbtlearn`
- Account: `kluwlaj-xx91273`
- Database: `AIRBNB`
- User: `dbt`
- Role: `transform`
- Warehouse: `COMPUTE_WH`
- Schema: `DEV`

### Profile 2: `snowflake-db`
- Account: `sl64643.ap-south-1`
- Database: `DBT_DB`
- User: `DBT_USER`
- Role: `DBT_ROLE`
- Warehouse: `compute_wh`
- Schema: `DBT_SCHEMA`

### Profile 3: `snowflake-db1` (Currently Used)
- Account: `tsl64643.ap-south-1`
- Database: `ANALYTICS`
- User: `TRANSFORM_USER`
- Role: `TRANSFORM_ROLE`
- Warehouse: `TRANSFORM_WH`
- Schema: `DBT`

## Setting the Password

**Important**: For security, the password is NOT stored in the profiles.yml file. You need to set it via environment variable:

### Windows PowerShell
```powershell
$env:SNOWFLAKE_PASSWORD = "Sarunkarthik@1001"
```

### Windows CMD
```cmd
set SNOWFLAKE_PASSWORD=Sarunkarthik@1001
```

### Linux/macOS
```bash
export SNOWFLAKE_PASSWORD="Sarunkarthik@1001"
```

### Optional: Schema Override
You can override the schema for different environments:
```powershell
# For dev environment (default)
$env:SNOWFLAKE_SCHEMA = "dbt_dev"

# For staging environment
$env:SNOWFLAKE_SCHEMA_STAGING = "dbt_staging"

# For production environment
$env:SNOWFLAKE_SCHEMA_PROD = "dbt_prod"
```

### Optional: Role Override
You can override the role if needed:
```powershell
# For dev environment (default)
$env:SNOWFLAKE_ROLE = "ACCOUNTADMIN"

# For staging environment
$env:SNOWFLAKE_ROLE_STAGING = "TRANSFORM_ROLE"

# For production environment
$env:SNOWFLAKE_ROLE_PROD = "TRANSFORM_ROLE"
```

## Switching to a Different Profile

If you want to use a different profile from your extension (e.g., `dbtlearn` or `snowflake-db`), update the following fields in `profiles.yml`:

1. **account**: Update to the profile's account identifier
2. **user**: Update to the profile's user
3. **database**: Update to the profile's database
4. **role**: Update to the profile's role
5. **warehouse**: Update to the profile's warehouse
6. **schema**: Update default schema or use environment variable

## Testing the Connection

After setting the password, test the connection:

```bash
dbt debug
```

Expected output:
```
Connection test: [OK connection ok]
```

## Notes

- The password is NOT committed to the repository for security reasons
- You must set the `SNOWFLAKE_PASSWORD` environment variable before running dbt commands
- The password contains special characters (`@`), so make sure to quote it properly in your shell
- Consider using a password manager or secure credential store for production
- The profile name in `profiles.yml` (`snowflake_lineage_poc`) matches the project name
