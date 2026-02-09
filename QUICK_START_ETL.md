# 🚀 Quick Start - ETL Pipeline with Parameterization

## What's New

All ETL notebooks in `question_synthesis/` are now **fully parameterized** and can be configured via environment variables!

---

## Quick Setup

### Step 1: Create Your Configuration

```bash
# Copy the template
cp env.template .env

# Edit with your values
nano .env
```

Update these key parameters in `.env`:
```bash
ETL_CATALOG_NAME=your_catalog
ETL_SCHEMA_NAME=your_schema  
ETL_SOURCE_TABLE_NAME=your_source_table
ETL_VS_ENDPOINT_NAME=your_vs_endpoint
```

---

## Running the Pipeline

### Option A: Run Notebooks Manually (Interactive)

1. **Open Databricks workspace**
2. **Navigate to notebooks:**
   - `question_synthesis/01_Table_MetaInfo_Update.ipynb`
   - `question_synthesis/02_Synthesize_Questions.ipynb`
   - `question_synthesis/03_VS_generation.ipynb`

3. **Configure widgets** (optional - defaults will use env vars):
   - `catalog_name`: Your catalog
   - `schema_name`: Your schema
   - `table_name`: Varies by notebook
   
4. **Run each notebook in order**

### Option B: Using Databricks CLI (Automated)

```bash
# Set environment variables
export ETL_CATALOG_NAME=yyang
export ETL_SCHEMA_NAME=csv_health
export ETL_SOURCE_TABLE_NAME=genie_example_data_apc

# Run notebook 01
databricks workspace run \
  --notebook-path /Workspace/path/to/01_Table_MetaInfo_Update \
  --parameters catalog_name=$ETL_CATALOG_NAME \
  --parameters schema_name=$ETL_SCHEMA_NAME \
  --parameters table_name=$ETL_SOURCE_TABLE_NAME

# Run notebook 02
databricks workspace run \
  --notebook-path /Workspace/path/to/02_Synthesize_Questions \
  --parameters catalog_name=$ETL_CATALOG_NAME \
  --parameters schema_name=$ETL_SCHEMA_NAME

# Run notebook 03
databricks workspace run \
  --notebook-path /Workspace/path/to/03_VS_generation \
  --parameters catalog_name=$ETL_CATALOG_NAME \
  --parameters schema_name=$ETL_SCHEMA_NAME \
  --parameters vs_endpoint_name=$ETL_VS_ENDPOINT_NAME
```

### Option C: Using Databricks Workflows (Production)

Create a Databricks Job with 3 sequential tasks:

```yaml
name: GenAI_Data_Assistant_Question_Synthesis_Pipeline
tasks:
  - task_key: enhance_metadata
    notebook:
      path: /Workspace/path/to/01_Table_MetaInfo_Update
      base_parameters:
        catalog_name: "{{job.parameters.catalog}}"
        schema_name: "{{job.parameters.schema}}"
        table_name: "{{job.parameters.source_table}}"
    
  - task_key: synthesize_questions
    depends_on: [enhance_metadata]
    notebook:
      path: /Workspace/path/to/02_Synthesize_Questions
      base_parameters:
        catalog_name: "{{job.parameters.catalog}}"
        schema_name: "{{job.parameters.schema}}"
    
  - task_key: create_vector_index
    depends_on: [synthesize_questions]
    notebook:
      path: /Workspace/path/to/03_VS_generation
      base_parameters:
        catalog_name: "{{job.parameters.catalog}}"
        schema_name: "{{job.parameters.schema}}"
        vs_endpoint_name: "{{job.parameters.vs_endpoint}}"
```

---

## Pipeline Output

After running all 3 notebooks, you'll have:

### Tables Created:
```
{catalog}.{schema}.{source_table}_ai_comment        # Enhanced metadata
{catalog}.{schema}.questions_table                   # Synthetic questions
{catalog}.{schema}.aisynthesized_questions_table    # Audit table
```

### Vector Search Assets:
```
Endpoint: vs_endpoint_{vs_endpoint_name}
Index: {catalog}.{schema}.questions_table_vs
```

### Example with Defaults:
```
yyang.csv_health.genie_example_data_apc_ai_comment
yyang.csv_health.questions_table
yyang.csv_health.questions_table_vs
vs_endpoint_genai_demo
```

---

## Verification

### Check Tables Exist:
```sql
-- In Databricks SQL
SELECT COUNT(*) FROM yyang.csv_health.questions_table;
-- Should show ~200+ questions
```

### Check Vector Index:
```python
from databricks.vector_search.client import VectorSearchClient

vsc = VectorSearchClient()
index = vsc.get_index("yyang.csv_health.questions_table_vs")

# Should show ONLINE status
print(index.describe()['status']['detailed_state'])

# Test search
results = index.similarity_search(
    query_text="show rebate data",
    columns=["query"],
    num_results=5
)
print(results)
```

### Test in App:
```bash
# Update .env
VECTOR_SEARCH_NAME=yyang.csv_health.questions_table_vs

# Start app
python app.py

# Open http://localhost:8000
# Type in search box → autocomplete should work!
```

---

## Configuration Reference

### All Available Parameters:

| Category | Parameter | Purpose |
|----------|-----------|---------|
| **Common** | `ETL_CATALOG_NAME` | Databricks catalog |
| | `ETL_SCHEMA_NAME` | Databricks schema |
| **Notebook 01** | `ETL_SOURCE_TABLE_NAME` | Input table to enhance |
| | `ETL_DESTINATION_TABLE_SUFFIX` | Output table suffix |
| **Notebook 02** | `ETL_AI_COMMENT_TABLE_NAME` | Enhanced metadata input |
| | `ETL_QUESTIONS_TABLE_NAME` | Questions output table |
| | `ETL_NUM_SYNTHETIC_QUESTIONS` | Number of questions |
| | `ETL_LLM_ENDPOINT` | LLM model name |
| | `ETL_SEED_QUESTIONS_PATH` | Seed questions CSV path |
| **Notebook 03** | `ETL_VS_ENDPOINT_NAME` | VS endpoint name |
| | `ETL_EMBEDDING_MODEL` | Embedding model |
| | `ETL_PIPELINE_TYPE` | Sync mode (Continuous/Triggered) |

---

## Example Workflows

### Development Environment:
```bash
ETL_CATALOG_NAME=dev
ETL_SCHEMA_NAME=csv_health_dev
ETL_SOURCE_TABLE_NAME=rebate_data_sample
ETL_NUM_SYNTHETIC_QUESTIONS=50  # Smaller for testing
```

### Production Environment:
```bash
ETL_CATALOG_NAME=production
ETL_SCHEMA_NAME=csv_health
ETL_SOURCE_TABLE_NAME=rebate_data_full
ETL_NUM_SYNTHETIC_QUESTIONS=500  # More comprehensive
ETL_PIPELINE_TYPE=Continuous  # Auto-sync
```

---

## Documentation

📚 **Comprehensive Guide:**
- `question_synthesis/README_ETL_PARAMETERS.md`

📋 **Template:**
- `env.template`

⚙️ **Deployment Config:**
- `app.yaml`

📊 **Implementation Summary:**
- `PARAMETERIZATION_COMPLETE.md`

---

## Status

✅ **All notebooks parameterized**
✅ **Configuration files created**
✅ **Documentation complete**
✅ **Ready for production use**

**Date:** October 25, 2025


