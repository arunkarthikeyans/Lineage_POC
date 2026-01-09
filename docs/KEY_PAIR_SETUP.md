# Snowflake Key Pair Authentication Setup Guide

This guide explains how to set up and use key pair authentication for Snowflake, which is more secure than password authentication.

## ✅ What's Already Done

Your key pair has been generated and the files are located in the `key_gen/` folder:
- **Private Key**: `key_gen/rsa_key.p8` (keep this SECRET - never share or commit)
- **Public Key**: `key_gen/rsa_key.pub` (this needs to be added to Snowflake)

The `profiles.yml` has been updated to use key pair authentication.

## 🔐 Step 1: Add Public Key to Snowflake

You need to add your public key to your Snowflake user account. Here's how:

### Method 1: Using Snowflake Web Interface

1. **Log in to Snowflake** web interface
2. **Open a SQL worksheet**
3. **Run this SQL command** (replace the key with your actual public key):

```sql
ALTER USER sarunkarthik1001 SET RSA_PUBLIC_KEY='MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAw5MOJbai/GVnRTWdsxL+
fnDvm2010Yq96ds+zP8bSFSoKfSoIn4M97eAG4hJ0YlFWTJ7qRsy8B3bRZUpauUp
pSAVHMzxefD/iY61L0OVfvD4eH3r9boLupNzGqiCn2JbOkJEQVlbz9C7zTf++StK
uEg4zWQGNysNXloBKzpHeLJUWzNKxBNog+STAHw0MqyfCWDPlfK44Ja6jTeMpNPx
NOZyJL7eJuUzf2kTI+7KUed8Ujuvp5uW6QxF4CkTZaonqR+CqHRgWBR3xdYwIZoh
CHE8YcrEwBmeG7dR+hSSWqCmiBvNTXeX2GRkF2to9OZkup2/RO2bmqJyWjfLJnMK
JQIDAQAB';
```

**Important:** 
- Copy the ENTIRE public key content from `key_gen/rsa_key.pub` (including BEGIN and END lines)
- Remove any line breaks when pasting into the SQL command
- The key should be on a single line in the ALTER USER command

### Method 2: Using SnowSQL Command Line

```bash
snowsql -a hewvszy-oh78904 -u sarunkarthik1001

# Then run:
ALTER USER sarunkarthik1001 SET RSA_PUBLIC_KEY='YOUR_PUBLIC_KEY_HERE';
```

### Method 3: Extract Public Key Content

To get the public key content without line breaks:

**PowerShell:**
```powershell
$pubKey = Get-Content key_gen/rsa_key.pub -Raw
$pubKey = $pubKey -replace "-----BEGIN PUBLIC KEY-----`r?`n", ""
$pubKey = $pubKey -replace "-----END PUBLIC KEY-----`r?`n", ""
$pubKey = $pubKey -replace "`r?`n", ""
Write-Host $pubKey
```

**Linux/macOS/Bash:**
```bash
# Extract the key content (without BEGIN/END markers and newlines)
cat key_gen/rsa_key.pub | grep -v "BEGIN\|END" | tr -d '\n'
```

## 🔧 Step 2: Verify Key Pair Path

The `profiles.yml` is configured to look for the private key at:
- Default: `key_gen/rsa_key.p8` (relative to where dbt runs)
- Or set via: `SNOWFLAKE_PRIVATE_KEY_PATH` environment variable

### Option A: Use Default Path (Recommended)

Make sure you run dbt from the project root directory:
```bash
cd c:\AK-Learnings\Cursor_AI\Dbt_Lineage
dbt debug
```

### Option B: Set Custom Path via Environment Variable

If your key is in a different location:

**PowerShell:**
```powershell
$env:SNOWFLAKE_PRIVATE_KEY_PATH = "C:\path\to\your\rsa_key.p8"
```

**Linux/macOS:**
```bash
export SNOWFLAKE_PRIVATE_KEY_PATH="/path/to/your/rsa_key.p8"
```

### Option C: Use Absolute Path in profiles.yml

You can also update `profiles.yml` directly with an absolute path:
```yaml
private_key_path: "C:/AK-Learnings/Cursor_AI/Dbt_Lineage/key_gen/rsa_key.p8"
```

**Note:** Use forward slashes (`/`) even on Windows in dbt profiles.yml.

## 🔐 Step 3: Private Key Passphrase (If Encrypted)

If your private key is encrypted with a passphrase, set it:

**PowerShell:**
```powershell
$env:SNOWFLAKE_PRIVATE_KEY_PASSPHRASE = "your_passphrase_here"
```

**Linux/macOS:**
```bash
export SNOWFLAKE_PRIVATE_KEY_PASSPHRASE="your_passphrase_here"
```

If your key is NOT encrypted (no passphrase), you can leave this empty or unset.

## ✅ Step 4: Test the Connection

Test your key pair authentication:

```bash
dbt debug
```

Expected output:
```
Connection test: [OK connection ok]
```

If you see an error, check the troubleshooting section below.

## 🔒 Security Best Practices

1. **NEVER commit private keys** - The `.gitignore` already excludes `*.p8`, `*.pem`, and `*.key` files
2. **Protect the private key file** - Set proper file permissions:
   - Windows: Right-click → Properties → Security → Remove access for unauthorized users
   - Linux/macOS: `chmod 600 key_gen/rsa_key.p8`
3. **Use separate keys** for different environments (dev, staging, prod)
4. **Rotate keys periodically** (e.g., every 90 days)
5. **Never share private keys** - If compromised, revoke immediately in Snowflake

## 🐛 Troubleshooting

### Error: "Invalid private key"

**Possible causes:**
- Wrong path to private key file
- Private key file is corrupted
- Wrong key format

**Solutions:**
1. Verify the path: `Test-Path key_gen/rsa_key.p8` (PowerShell)
2. Check file exists and is readable
3. Verify key format: Should start with `-----BEGIN ENCRYPTED PRIVATE KEY-----` or `-----BEGIN PRIVATE KEY-----`

### Error: "Authentication failed"

**Possible causes:**
- Public key not added to Snowflake user
- Wrong public key added to Snowflake
- Private key doesn't match the public key in Snowflake

**Solutions:**
1. Verify public key in Snowflake:
   ```sql
   DESC USER sarunkarthik1001;
   ```
   Check the `RSA_PUBLIC_KEY_FP` field - it should match your key fingerprint.

2. Re-add the public key to Snowflake (see Step 1)

3. Verify key pair matches:
   ```bash
   # Check if keys match (they should be a pair)
   openssl rsa -in key_gen/rsa_key.p8 -pubout
   # Compare output with key_gen/rsa_key.pub
   ```

### Error: "File not found" or "Invalid path"

**Solutions:**
1. Use absolute path in `profiles.yml`
2. Or set `SNOWFLAKE_PRIVATE_KEY_PATH` environment variable
3. Verify path uses forward slashes (`/`) even on Windows

### Error: "Invalid passphrase"

**Solutions:**
1. If key is NOT encrypted, leave `private_key_passphrase` empty
2. If key IS encrypted, verify the passphrase is correct
3. Check for extra spaces or special characters in passphrase

## 📋 Quick Reference

### Current Configuration

- **Private Key Location**: `key_gen/rsa_key.p8`
- **Public Key Location**: `key_gen/rsa_key.pub`
- **Snowflake User**: `sarunkarthik1001`
- **Key Format**: RSA PKCS#8

### Environment Variables

```powershell
# Optional: Override private key path
$env:SNOWFLAKE_PRIVATE_KEY_PATH = "key_gen/rsa_key.p8"

# Optional: Set passphrase if key is encrypted
$env:SNOWFLAKE_PRIVATE_KEY_PASSPHRASE = ""
```

## 🔄 Switching Back to Password Authentication

If you need to switch back to password authentication temporarily:

1. **Update `profiles.yml`:**
   - Comment out the `private_key_path` lines
   - Uncomment the `password` line

2. **Set password environment variable:**
   ```powershell
   $env:SNOWFLAKE_PASSWORD = "Sarunkarthik@1001"
   ```

## 📚 Additional Resources

- [Snowflake Key Pair Authentication Documentation](https://docs.snowflake.com/en/user-guide/key-pair-auth)
- [dbt Snowflake Profile Documentation](https://docs.getdbt.com/reference/warehouse-profiles/snowflake-profile)
- [OpenSSL Key Generation Guide](https://docs.snowflake.com/en/user-guide/key-pair-auth.html#step-1-generate-the-private-key)
