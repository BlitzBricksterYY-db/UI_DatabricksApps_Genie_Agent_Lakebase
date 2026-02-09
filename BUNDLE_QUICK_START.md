# 🚀 Databricks Asset Bundle - Quick Start Guide

## Complete Bundle: App + ETL Pipeline with Dev/Prod Targets

---

## ⚡ Quick Commands

### Deploy to Development
```bash
./deploy.sh dev
# or
databricks bundle deploy --target dev
```

### Deploy to Production
```bash
./deploy.sh prod
# or
databricks bundle deploy --target prod
```

### Check Deployment
```bash
databricks bundle summary --target dev
databricks bundle summary --target prod
```

### Remove Deployment
```bash
./bundle_cleanup.sh dev
./bundle_cleanup.sh prod
```

---

## 🎯 What Gets Deployed

### For Each Target (dev/prod):

#### 1. **Dash Web Application**
- **App Name:** `genai-data-assistant-rebate-{target}`
- **Purpose:** AI-powered rebate chatbot
- **Includes:** All Python source files, requirements, config

#### 2. **ETL Pipeline Job**
- **Job Name:** `genai-data-assistant-etl-{target}`
- **Purpose:** Question synthesis workflow
- **Tasks:** 3 sequential notebook tasks

---

## 📊 Environment Comparison

| Feature | Dev | Prod |
|---------|-----|------|
| **App Name** | genai-data-assistant-rebate-dev | genai-data-assistant-rebate-prod |
| **Job Name** | genai-data-assistant-etl-dev | genai-data-assistant-etl-prod |
| **Catalog** | yyang | production |
| **Debug Mode** | Enabled | Disabled |
| **Cluster Type** | Standard_DS3_v2 | Standard_DS4_v2 |
| **Workers** | 2 | 4 |
| **Questions** | 200 | 500 |
| **Vector Index** | yyang.csv_health.questions_table_vs | production.csv_health.questions_table_vs |

---

## 🔄 Complete Workflow

### Step 1: Validate
```bash
# Check dev configuration
databricks bundle validate --target dev

# Check prod configuration  
databricks bundle validate --target prod
```

### Step 2: Deploy to Dev
```bash
databricks bundle deploy --target dev
```

**Creates:**
- ✅ App: genai-data-assistant-rebate-dev
- ✅ Job: genai-data-assistant-etl-dev

### Step 3: Test in Dev
```bash
# Get app URL
databricks bundle summary --target dev | grep "URL:"

# Run ETL pipeline
databricks jobs run-now 794099211204679
```

### Step 4: Deploy to Prod
```bash
# When dev testing is successful
databricks bundle deploy --target prod
```

**Creates:**
- ✅ App: genai-data-assistant-rebate-prod
- ✅ Job: genai-data-assistant-etl-prod

---

## 📱 Access Your Deployed Apps

### Development App:
```
https://adb-984752964297111.11.azuredatabricks.net/apps/genai-data-assistant-rebate-dev
```

### Production App (after deployment):
```
https://adb-984752964297111.11.azuredatabricks.net/apps/genai-data-assistant-rebate-prod
```

### ETL Jobs:
```
Workspace → Workflows → Jobs
Look for: genai-data-assistant-etl-dev or genai-data-assistant-etl-prod
```

---

## 🎓 Understanding Targets

### Dev Target (Default)
- **Purpose:** Development and testing
- **Mode:** development
- **Default:** Yes (used when no target specified)
- **Resources:** Smaller, optimized for testing
- **Debug:** Enabled for troubleshooting

### Prod Target
- **Purpose:** Production deployment
- **Mode:** production (enforces safeguards)
- **Root Path:** Explicitly set (required)
- **Resources:** Larger, optimized for performance
- **Debug:** Disabled for security

---

## 🛠️ Common Operations

### View Deployed Resources
```bash
# Dev
databricks bundle summary --target dev

# Prod
databricks bundle summary --target prod
```

### Update Deployment
```bash
# Make code changes, then redeploy
databricks bundle deploy --target dev

# Forces update of existing resources
```

### Run ETL Pipeline
```bash
# Get job ID from summary
databricks bundle summary --target dev

# Run the job
databricks jobs run-now <job-id>
```

### Delete Deployment
```bash
# Remove all resources
databricks bundle destroy --target dev --auto-approve
```

---

## 📋 Pre-Deployment Checklist

Before deploying:
- [ ] Code tested locally (`python app.py`)
- [ ] All tests passing
- [ ] `requirements.txt` up to date
- [ ] Environment variables configured
- [ ] Bundle validates (`databricks bundle validate`)
- [ ] Databricks CLI authenticated

---

## 🔐 Authentication Setup

### Option 1: Environment Variables
```bash
export DATABRICKS_HOST='https://your-workspace.azuredatabricks.net/'
export DATABRICKS_TOKEN='your-personal-access-token'
```

### Option 2: Databricks CLI Config
```bash
databricks configure --token
# Enter host and token when prompted
```

### Option 3: Load from .env
```bash
# Already handled by deploy.sh script
# Just make sure .env has DATABRICKS_HOST and DATABRICKS_TOKEN
```

---

## 📊 Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  databricks.yml (Bundle Configuration)                      │
│                                                              │
│  ┌──────────────────────┐  ┌──────────────────────┐        │
│  │   Dev Target         │  │   Prod Target        │        │
│  ├──────────────────────┤  ├──────────────────────┤        │
│  │ • catalog: yyang     │  │ • catalog: production│        │
│  │ • debug: true        │  │ • debug: false       │        │
│  │ • cluster: DS3_v2    │  │ • cluster: DS4_v2    │        │
│  │ • workers: 2         │  │ • workers: 4         │        │
│  └──────────────────────┘  └──────────────────────┘        │
│            ↓                         ↓                       │
│  ┌──────────────────────┐  ┌──────────────────────┐        │
│  │  App (Dev)           │  │  App (Prod)          │        │
│  │  genai-data-assistant-rebate-  │  │  genai-data-assistant-rebate-  │        │
│  │  dev                 │  │  prod                │        │
│  └──────────────────────┘  └──────────────────────┘        │
│            ↓                         ↓                       │
│  ┌──────────────────────┐  ┌──────────────────────┐        │
│  │  ETL Job (Dev)       │  │  ETL Job (Prod)      │        │
│  │  genai-data-assistant-etl-dev  │  │  genai-data-assistant-etl-prod │        │
│  │  • Task 1: Metadata  │  │  • Task 1: Metadata  │        │
│  │  • Task 2: Questions │  │  • Task 2: Questions │        │
│  │  • Task 3: VS Index  │  │  • Task 3: VS Index  │        │
│  └──────────────────────┘  └──────────────────────┘        │
└─────────────────────────────────────────────────────────────┘
```

---

## ✨ Key Features

### ✅ Implemented:
- Multi-environment support (dev/prod)
- Automated deployment scripts
- App + ETL pipeline in one bundle
- Environment-specific configuration
- Azure workspace compatible
- Production safeguards
- Parameterized notebooks
- Automated ETL workflow

### 🎯 Benefits:
- One command deployment
- Consistent environments
- Version controlled configuration
- Easy rollback
- Scalable to more targets

---

## 📞 Support

### Documentation:
- **Bundle Guide:** `DATABRICKS_BUNDLE_GUIDE.md`
- **Test Report:** `COMPLETE_BUNDLE_TEST_REPORT.md`
- **Main README:** `README.md`

### Troubleshooting:
- Check validation: `databricks bundle validate`
- View logs: Check Databricks workspace
- Test locally first: `python app.py`

---

**Quick Start Date:** October 25, 2025  
**Status:** ✅ Ready for Use

