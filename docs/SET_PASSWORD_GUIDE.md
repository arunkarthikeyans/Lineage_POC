# How to Set Password Environment Variable

This guide explains different methods to set the `SNOWFLAKE_PASSWORD` environment variable for your dbt project.

## 🚀 Quick Method (Easiest)

### Using the Helper Script

We've created a helper script for Windows PowerShell:

```powershell
# Navigate to your project directory
cd c:\AK-Learnings\Cursor_AI\Dbt_Lineage

# Run the script
.\set_password.ps1

# Then test the connection
dbt debug
```

This script sets the password for your current PowerShell session.

---

## 📝 Manual Methods

### Method 1: Temporary Setting (Current Session Only)

**Windows PowerShell:**
```powershell
$env:SNOWFLAKE_PASSWORD = "Sarunkarthik@1001"
```

**Windows CMD:**
```cmd
set SNOWFLAKE_PASSWORD=Sarunkarthik@1001
```

**Linux/macOS:**
```bash
export SNOWFLAKE_PASSWORD="Sarunkarthik@1001"
```

**Note:** This setting is only valid for the current terminal session. When you close the terminal, it's gone.

---

### Method 2: Permanent Setting (All Sessions)

#### Windows - Using System Properties (GUI)

1. **Open System Properties:**
   - Press `Windows Key + R`
   - Type `sysdm.cpl` and press Enter
   - Click the **"Advanced"** tab
   - Click **"Environment Variables"** button

2. **Add User Variable:**
   - Under "User variables", click **"New"**
   - Variable name: `SNOWFLAKE_PASSWORD`
   - Variable value: `Sarunkarthik@1001`
   - Click **"OK"** on all dialogs

3. **Restart your terminal** for changes to take effect

#### Windows - Using PowerShell (Permanent)

```powershell
# Set for current user (persistent)
[System.Environment]::SetEnvironmentVariable('SNOWFLAKE_PASSWORD', 'Sarunkarthik@1001', 'User')

# Restart your terminal/PowerShell window
```

#### Windows - Using Command Prompt (Permanent)

```cmd
setx SNOWFLAKE_PASSWORD "Sarunkarthik@1001"
```

**Note:** After using `setx`, you need to close and reopen your terminal.

---

### Method 3: Using .env File (Recommended for Development)

Create a `.env` file in your project root (already in .gitignore):

1. **Create `.env` file:**
   ```bash
   SNOWFLAKE_PASSWORD=Sarunkarthik@1001
   ```

2. **Load it before running dbt:**

   **PowerShell:**
   ```powershell
   Get-Content .env | ForEach-Object {
       $name, $value = $_.split('=')
       Set-Item -Path "env:$name" -Value $value
   }
   ```

   **Bash (Git Bash/WSL):**
   ```bash
   export $(cat .env | xargs)
   ```

   Or use `python-dotenv` package (if installed):
   ```powershell
   # Install python-dotenv first
   pip install python-dotenv
   
   # Then create a .env loader script
   ```

---

### Method 4: Add to PowerShell Profile (Windows)

Edit your PowerShell profile to automatically load the password:

1. **Find your profile path:**
   ```powershell
   $PROFILE
   ```

2. **Open the profile in Notepad:**
   ```powershell
   notepad $PROFILE
   ```

3. **Add this line:**
   ```powershell
   $env:SNOWFLAKE_PASSWORD = "Sarunkarthik@1001"
   ```

4. **Save and reload:**
   ```powershell
   . $PROFILE
   ```

Now the password will be set every time you open PowerShell.

---

## ✅ Verify the Environment Variable is Set

Check if the variable is set correctly:

**Windows PowerShell:**
```powershell
$env:SNOWFLAKE_PASSWORD
```

**Windows CMD:**
```cmd
echo %SNOWFLAKE_PASSWORD%
```

**Linux/macOS:**
```bash
echo $SNOWFLAKE_PASSWORD
```

You should see: `Sarunkarthik@1001`

---

## 🧪 Test Your Connection

After setting the password, test your dbt connection:

```bash
dbt debug
```

Expected output:
```
Connection test: [OK connection ok]
```

---

## ⚠️ Security Best Practices

1. **Never commit passwords to git** - The `.env` file is already in `.gitignore`
2. **Use environment variables** - Never hardcode passwords in code
3. **For production** - Use secure credential managers:
   - AWS Secrets Manager
   - Azure Key Vault
   - HashiCorp Vault
   - Windows Credential Manager
4. **Rotate passwords regularly**
5. **Use key pair authentication** for production (more secure than passwords)

---

## 🔧 Troubleshooting

### Issue: Environment variable not found

**Solution:**
- Make sure you set it in the same terminal session you're using
- If using permanent settings, restart your terminal
- Verify with `echo $env:SNOWFLAKE_PASSWORD` (PowerShell)

### Issue: Special characters in password

If your password contains special characters (like `@`, `!`, `$`), make sure to:
- Use quotes in PowerShell: `$env:SNOWFLAKE_PASSWORD = "Sarunkarthik@1001"`
- Use quotes in Bash: `export SNOWFLAKE_PASSWORD="Sarunkarthik@1001"`
- In CMD, special characters might need escaping or quotes

### Issue: Password works in terminal but not in IDE

Some IDEs (like VS Code, Cursor) have their own terminal environment. You may need to:
- Set the environment variable in the IDE's settings
- Or use the IDE's integrated terminal after setting the variable

---

## 📚 Additional Resources

- [dbt Profiles Documentation](https://docs.getdbt.com/docs/core/connect-data-platform/profiles.yml)
- [Windows Environment Variables Guide](https://learn.microsoft.com/en-us/windows/win32/procthread/environment-variables)
- [PowerShell Environment Variables](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_environment_variables)

---

## 💡 Recommended Approach for This Project

For local development, we recommend:

1. **Use the helper script** (`set_password.ps1`) for quick setup
2. **Or set it permanently** using System Properties (Method 2) if you'll use it frequently
3. **For production**, use secure credential managers instead of environment variables
