# Quick Start Guide

## ✅ Configuration Complete!

Your `profiles.yml` has been configured to use **Key Pair Authentication** (more secure than passwords).

## 🚀 Get Started in 3 Steps

### Step 1: Set Up Key Pair Authentication (Required)

**A. Add Public Key to Snowflake:**

1. Run the helper script to get the SQL command:
   ```powershell
   .\get_public_key.ps1
   ```

2. Copy the SQL command and run it in Snowflake web interface:
   ```sql
   ALTER USER sarunkarthik1001 SET RSA_PUBLIC_KEY='YOUR_PUBLIC_KEY_HERE';
   ```

**B. (Optional) Set Private Key Path:**

The default path is already configured, but you can override it:
```powershell
$env:SNOWFLAKE_PRIVATE_KEY_PATH = "C:/AK-Learnings/Cursor_AI/Dbt_Lineage/key_gen/rsa_key.p8"
```

**For detailed key pair setup instructions, see:** [docs/KEY_PAIR_SETUP.md](docs/KEY_PAIR_SETUP.md)

### Step 2: Test Connection

```bash
dbt debug
```

You should see:
```
Connection test: [OK connection ok]
```

### Step 3: Install Dependencies & Run

```bash
# Install dbt packages
dbt deps

# Run all models
dbt run

# Run tests
dbt test

# Generate documentation
dbt docs generate
dbt docs serve
```

## 📋 Current Configuration

- **Account**: `hewvszy-oh78904` (AWS)
- **Database**: `LINEAGE_POC_DB`
- **User**: `sarunkarthik1001`
- **Role**: `ACCOUNTADMIN` (default, can be overridden)
- **Warehouse**: `COMPUTE_WH`
- **Schema**: `dbt_dev` (default, can be overridden)
- **Threads**: 4

## 🔄 Environment-Specific Runs

```bash
# Development (default)
dbt run --target dev

# Staging
dbt run --target staging

# Production
dbt run --target prod
```

## 📚 Need More Help?

- **Setting Password**: See [docs/SET_PASSWORD_GUIDE.md](docs/SET_PASSWORD_GUIDE.md) - Detailed guide with multiple methods
- **Connection Details**: See [docs/connection_setup.md](docs/connection_setup.md)
- **Extension Profiles**: See [docs/extension_profiles_info.md](docs/extension_profiles_info.md)
- **Full Setup Guide**: See [docs/setup_instructions.md](docs/setup_instructions.md)

## ⚠️ Important Notes

1. **Password Security**: Never commit your password to git. Always use environment variables.
2. **Source Database**: Source tables are expected in the `LINEAGE_POC_DB.SOURCE_LAYER` schema.
3. **Schema Override**: You can override schemas using environment variables (see extension_profiles_info.md).

## 🎯 Next Steps

1. Create source tables in Snowflake (`LINEAGE_POC_DB.SOURCE_LAYER` schema)
2. Set the password environment variable: `$env:SNOWFLAKE_PASSWORD = "Sarunkarthik@1001"`
3. Run `dbt debug` to verify connection
4. Run `dbt run` to build your models
5. Explore lineage with `dbt docs serve`
