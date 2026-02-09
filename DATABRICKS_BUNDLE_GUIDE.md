# 📦 Databricks Asset Bundle (DAB) Guide

## Overview

This project is configured as a **Databricks Asset Bundle** for streamlined deployment and management of the Your Organization GenAI Rebate Assistant application.

---

## ✅ Bundle Validation & Deployment Test Results

### Status: **SUCCESS** ✅

**Bundle Name:** `genai_data_assistant`  
**Target:** `default`  
**Workspace:** `https://adb-984752964297111.11.azuredatabricks.net/`  
**User:** `yang.yang@databricks.com`  

**Deployed App:**
- **Name:** `genai-data-assistant-rebate-assistant`
- **URL:** https://adb-984752964297111.11.azuredatabricks.net/apps/genai-data-assistant-rebate-assistant
- **Status:** ✅ Deployed Successfully

---

## 📋 Bundle Structure

```
genai-data-assistant/
├── databricks.yml              # Main bundle configuration
├── app.yaml                    # App-specific configuration (auto-used)
├── app.py                      # Main application
├── DatabricksChatbot.py        # Chatbot implementation
├── genie_api_utils.py          # API utilities
├── requirements.txt            # Python dependencies
├── env.template                # Environment variable template
└── question_synthesis/         # ETL notebooks (optional deployment)
    ├── 01_Table_MetaInfo_Update.ipynb
    ├── 02_Synthesize_Questions.ipynb
    └── 03_VS_generation.ipynb
```

---

## 🚀 Quick Start

### Prerequisites

1. **Install Databricks CLI:**
   ```bash
   # Using Homebrew (macOS)
   brew tap databricks/tap
   brew install databricks
   
   # Using pip
   pip install databricks-cli
   ```

2. **Configure Authentication:**
   ```bash
   # Set environment variables
   export DATABRICKS_HOST='https://your-workspace.azuredatabricks.net/'
   export DATABRICKS_TOKEN='your-personal-access-token'
   
   # Or configure CLI
   databricks configure --token
   ```

### Basic Commands

#### Validate Bundle
```bash
cd /path/to/genai-data-assistant
databricks bundle validate
```

**Expected Output:**
```
Name: genai_data_assistant
Target: default
Workspace:
  Host: https://...
  User: your.email@databricks.com
  Path: /Workspace/Users/...

Validation OK!
```

#### Deploy Bundle
```bash
databricks bundle deploy --target default
```

**What Happens:**
1. ✅ Uploads all Python files to Databricks workspace
2. ✅ Creates/updates the Dash app
3. ✅ Configures environment variables from `app.yaml`
4. ✅ Makes app accessible at workspace URL

#### Check Deployment Status
```bash
databricks bundle summary
```

**Output:**
```
Resources:
  Apps:
    genai_data_assistant:
      Name: genai-data-assistant-rebate-assistant
      URL:  https://your-workspace.../apps/genai-data-assistant-rebate-assistant
```

#### Destroy/Remove Deployment
```bash
databricks bundle destroy --target default
```

---

## 🎯 Bundle Configuration (databricks.yml)

### Key Sections:

#### 1. Bundle Metadata
```yaml
bundle:
  name: genai_data_assistant
```

#### 2. Variables
```yaml
variables:
  catalog_name:
    description: "Unity Catalog name"
    default: yyang
  
  schema_name:
    description: "Schema name"
    default: csv_health
  
  genie_space_id:
    description: "Databricks Genie Space ID"
    default: 01f096815e8b1189b3d4cb4922764481
```

#### 3. Sync Configuration
```yaml
sync:
  include:
    - "*.py"
    - "requirements.txt"
    - "app.yaml"
  exclude:
    - ".venv/**"
    - "__pycache__/**"
    - "*.log"
    - ".env"
```

#### 4. App Resource
```yaml
resources:
  apps:
    genai_data_assistant:
      name: genai-data-assistant-rebate-assistant
      description: "AI-powered healthcare rebate analysis chatbot"
      source_code_path: ${workspace.file_path}
```

---

## 🔄 Deployment Workflow

### Step-by-Step Process:

```mermaid
graph TD
    A[Local Development] --> B[Bundle Validate]
    B --> C{Valid?}
    C -->|Yes| D[Bundle Deploy]
    C -->|No| E[Fix Errors]
    E --> B
    D --> F[Files Uploaded]
    F --> G[App Created/Updated]
    G --> H[App Running]
    H --> I[Access via URL]
```

### Detailed Steps:

1. **Development:**
   - Make changes to Python files locally
   - Test with `python app.py`
   - Commit to version control

2. **Validation:**
   ```bash
   databricks bundle validate
   ```
   - Checks YAML syntax
   - Verifies resource definitions
   - Validates variable references

3. **Deployment:**
   ```bash
   databricks bundle deploy
   ```
   - Syncs files to workspace
   - Creates/updates Databricks App
   - Applies configuration from app.yaml

4. **Verification:**
   ```bash
   databricks bundle summary
   ```
   - Shows deployment status
   - Provides app URL
   - Lists all resources

5. **Access:**
   - Open app URL in browser
   - App is live and running

---

## 🌍 Multi-Environment Deployment

### Development Environment
```bash
databricks bundle deploy --target dev
```

### Production Environment  
```bash
databricks bundle deploy --target prod
```

### Custom Environment
Add to `databricks.yml`:
```yaml
targets:
  staging:
    mode: development
    workspace:
      host: https://staging-workspace.azuredatabricks.net/
    variables:
      catalog_name: staging
      schema_name: csv_health_staging
```

---

## 📝 What Gets Deployed

### Included Files:
- ✅ `app.py` - Main application
- ✅ `DatabricksChatbot.py` - Chatbot logic
- ✅ `genie_api_utils.py` - API utilities
- ✅ `requirements.txt` - Dependencies
- ✅ `app.yaml` - App configuration

### Excluded Files:
- ❌ `.venv/` - Virtual environment
- ❌ `__pycache__/` - Python cache
- ❌ `*.log` - Log files
- ❌ `.env` - Local environment (secrets)
- ❌ `*.md` - Documentation
- ❌ `test_*.py` - Test files
- ❌ `tests/` - Test suite

---

## 🔧 Configuration Management

### App Configuration (`app.yaml`)
The bundle automatically uses `app.yaml` for app-specific configuration:
- Environment variables
- Command to run
- Resource requirements

### Bundle Configuration (`databricks.yml`)
Controls bundle-level settings:
- Workspace targeting
- File sync patterns
- Resource definitions
- Variable management

### Environment Variables
Managed through:
1. **Local:** `.env` file (not deployed)
2. **Deployment:** `app.yaml` (deployed)
3. **Bundle Variables:** `databricks.yml` (templating)

---

## 🧪 Testing the Bundle

### Validation Test
```bash
# Check bundle configuration
databricks bundle validate

# Expected: "Validation OK!"
```

### Deployment Test
```bash
# Deploy to workspace
databricks bundle deploy --target default

# Expected: "Deployment complete!"
```

### Verification Test
```bash
# Check what was deployed
databricks bundle summary

# Expected: Shows app name and URL
```

### Access Test
```bash
# Get the app URL
databricks bundle summary | grep URL

# Open in browser and test functionality
```

---

## 📊 Bundle Operations

### Common Commands

| Command | Purpose | When to Use |
|---------|---------|-------------|
| `databricks bundle validate` | Check configuration | Before every deploy |
| `databricks bundle deploy` | Deploy to workspace | When ready to publish |
| `databricks bundle summary` | View deployed resources | After deployment |
| `databricks bundle destroy` | Remove deployment | Clean up environment |
| `databricks bundle run` | Execute jobs/tasks | Run ETL pipeline |

### Advanced Commands

```bash
# Deploy with specific variable values
databricks bundle deploy \
  --var="catalog_name=production" \
  --var="debug_mode=false"

# Deploy to specific target
databricks bundle deploy --target prod

# Force re-upload all files
databricks bundle deploy --force-lock

# View computed configuration
databricks bundle validate --output json
```

---

## 🔐 Security & Secrets

### DO NOT include in bundle:
- ❌ `.env` files (excluded by sync rules)
- ❌ Personal access tokens (use Databricks secrets)
- ❌ API keys or credentials
- ❌ Customer data

### Use Databricks Secrets:
```yaml
# In databricks.yml
env:
  - name: DATABRICKS_TOKEN
    value: ${secrets/your-org/databricks-token}
```

### Best Practices:
1. Store secrets in Databricks Secret Scopes
2. Use service principals for production
3. Rotate tokens regularly
4. Limit permissions to minimum required

---

## 🛠️ Troubleshooting

### Issue: "Validation failed"
```bash
# Check YAML syntax
databricks bundle validate --output json

# Common issues:
# - Indentation errors
# - Missing required fields
# - Invalid variable references
```

### Issue: "Deployment failed"
```bash
# Check deployment log
cat bundle_deploy_test.log

# Common issues:
# - App name too long (max 30 chars)
# - Missing source_code_path
# - Invalid workspace permissions
```

### Issue: "Cannot access deployed app"
```bash
# Get app URL
databricks bundle summary

# Verify app status in Databricks UI:
# Workspace → Apps → genai-data-assistant-rebate-assistant

# Check app logs for errors
```

### Issue: "Authentication failed"
```bash
# Verify credentials
echo $DATABRICKS_HOST
echo $DATABRICKS_TOKEN

# Test connection
databricks workspace list /

# Reconfigure if needed
databricks configure --token
```

---

## 📈 CI/CD Integration

### GitHub Actions Example:

```yaml
name: Deploy to Databricks

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Databricks CLI
        run: |
          curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh | sh
      
      - name: Deploy Bundle
        env:
          DATABRICKS_HOST: ${{ secrets.DATABRICKS_HOST }}
          DATABRICKS_TOKEN: ${{ secrets.DATABRICKS_TOKEN }}
        run: |
          databricks bundle validate
          databricks bundle deploy --target prod
```

---

## 🎯 Deployment Checklist

### Before Deployment:
- [ ] All code changes committed
- [ ] Tests passing locally
- [ ] `requirements.txt` up to date
- [ ] `app.yaml` configured correctly
- [ ] Bundle validated successfully

### During Deployment:
- [ ] Run `databricks bundle validate`
- [ ] Run `databricks bundle deploy`
- [ ] Check for deployment errors
- [ ] Note the deployed app URL

### After Deployment:
- [ ] Verify app URL is accessible
- [ ] Test app functionality
- [ ] Check app logs for errors
- [ ] Monitor performance
- [ ] Document deployment

---

## 📚 Additional Resources

### Databricks Documentation:
- [Asset Bundles Overview](https://docs.databricks.com/en/dev-tools/bundles/index.html)
- [Bundle Configuration Reference](https://docs.databricks.com/en/dev-tools/bundles/reference.html)
- [App Deployment Guide](https://docs.databricks.com/en/apps/index.html)

### Project Documentation:
- `README.md` - Complete project documentation
- `STARTUP_GUIDE.md` - Local development guide
- `env.template` - Environment variable template
- `QUICK_START_ETL.md` - ETL pipeline guide

---

## ✅ Verification Results

### Bundle Validation: **PASSED** ✅
```
Validation OK!
```

### Bundle Deployment: **SUCCESS** ✅
```
Deploying resources...
Updating deployment state...
Deployment complete!
```

### Deployed Resources: **CONFIRMED** ✅
```
Apps:
  genai_data_assistant:
    Name: genai-data-assistant-rebate-assistant
    URL:  https://adb-984752964297111.11.azuredatabricks.net/apps/genai-data-assistant-rebate-assistant
```

---

## 🎉 Summary

✅ **Bundle Created**: `databricks.yml` configured  
✅ **Validation**: Passed with no errors  
✅ **Deployment**: Successful to workspace  
✅ **App URL**: Generated and accessible  
✅ **Configuration**: Uses existing `app.yaml`  
✅ **Documentation**: Complete guide created  

**The Databricks Asset Bundle is production-ready!**

---

**Date:** October 25, 2025  
**Status:** ✅ Implemented and Tested  
**Ready for:** Production deployment

