# ETL Pipeline Parameters Configuration

## Overview

The question synthesis ETL pipeline consists of 3 Databricks notebooks (now converted from .ipynb to .py format) that are fully parameterized for easy configuration and reuse across different environments. All parameters can be set via environment variables in `.env` or `app.yaml`.

## Configuration Files

### 1. `env.template` / `.env` (Local Development)
Template file for local `.env` configuration. Copy to `.env` and update with your values:

```bash
cp env.template .env
# Edit .env with your actual values
```

### 2. `app.yaml` (Deployment)
Deployment configuration with all ETL parameters pre-configured for Databricks Apps.

---

## Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                  ETL Pipeline Flow                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  01_Table_MetaInfo_Update.py                                    │
│  ↓                                                               │
│  Reads source table → AI enhances column comments               │
│  → Saves to: {table_name}_ai_comment                           │
│                                                                  │
│  ↓                                                               │
│                                                                  │
│  02_Synthesize_Questions.py                                     │
│  ↓                                                               │
│  Reads AI-enhanced metadata → Generates synthetic questions     │
│  → Saves to: questions_table                                    │
│                                                                  │
│  ↓                                                               │
│                                                                  │
│  03_VS_generation.py                                            │
│  ↓                                                               │
│  Reads questions_table → Creates vector search index            │
│  → Creates: questions_table_vs                                  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Parameter Reference

### Common Parameters (All Notebooks)

These parameters are read from environment variables and have default values:

| Parameter | Environment Variable | Default Value | Description |
|-----------|----------------------|---------------|-------------|
| `catalog_name` | `ETL_CATALOG_NAME` | `yyang` | Databricks catalog name |
| `schema_name` | `ETL_SCHEMA_NAME` | `csv_health` | Databricks schema name |

### Notebook 01: Table MetaInfo Update

**File:** `01_Table_MetaInfo_Update.py`

**Purpose:** Enhances table column descriptions using AI

| Parameter | Environment Variable | Default Value | Description |
|-----------|----------------------|---------------|-------------|
| `table_name` | `ETL_SOURCE_TABLE_NAME` | `genie_example_data_apc` | Source table to enhance |
| `destination_table_suffix` | `ETL_DESTINATION_TABLE_SUFFIX` | `_ai_comment` | Suffix for output table |
| LLM Endpoint | `ETL_LLM_ENDPOINT` | `databricks-llama-4-maverick` | LLM model endpoint for AI enhancement |

**Widget Parameters in Notebook:**
```python
dbutils.widgets.text("catalog_name", os.getenv("ETL_CATALOG_NAME", "yyang"))
dbutils.widgets.text("schema_name", os.getenv("ETL_SCHEMA_NAME", "csv_health"))
dbutils.widgets.text("table_name", os.getenv("ETL_SOURCE_TABLE_NAME", "genie_example_data_apc"))
dbutils.widgets.text("destination_table_suffix", os.getenv("ETL_DESTINATION_TABLE_SUFFIX", "_ai_comment"))
```

**Output Table:**
- `{catalog}.{schema}.{table_name}{destination_table_suffix}`
- Example: `yyang.csv_health.genie_example_data_apc_ai_comment`

---

### Notebook 02: Synthesize Questions

**File:** `02_Synthesize_Questions.py`

**Purpose:** Generates synthetic BI questions using LLM

| Parameter | Environment Variable | Default Value | Description |
|-----------|----------------------|---------------|-------------|
| `table_name` | `ETL_AI_COMMENT_TABLE_NAME` | `genie_example_data_apc_ai_comment` | Input table with AI comments |
| `questions_table_name` | `ETL_QUESTIONS_TABLE_NAME` | `questions_table` | Output questions table |
| `num_syn` | `ETL_NUM_SYNTHETIC_QUESTIONS` | `200` | Number of questions to generate |
| LLM Endpoint | `ETL_LLM_ENDPOINT` | `databricks-llama-4-maverick` | LLM model endpoint |
| Seed Questions Path | `ETL_SEED_QUESTIONS_PATH` | `/Volumes/yyang/csv_health/data/Questions (Sheet1).csv` | Path to seed questions CSV |

**Widget Parameters in Notebook:**
```python
dbutils.widgets.text("catalog_name", os.getenv("ETL_CATALOG_NAME", "yyang"))
dbutils.widgets.text("schema_name", os.getenv("ETL_SCHEMA_NAME", "csv_health"))
dbutils.widgets.text("table_name", os.getenv("ETL_AI_COMMENT_TABLE_NAME", "genie_example_data_apc_ai_comment"))
```

**Internal Variables (from environment):**
```python
num_syn = int(os.getenv("ETL_NUM_SYNTHETIC_QUESTIONS", "200"))
chosen_endpoint = os.getenv("ETL_LLM_ENDPOINT", "databricks-llama-4-maverick")
seed_questions_path = os.getenv("ETL_SEED_QUESTIONS_PATH", "/Volumes/yyang/csv_health/data/Questions (Sheet1).csv")
questions_table_name = os.getenv("ETL_QUESTIONS_TABLE_NAME", "questions_table")
```

**Output Tables:**
- `{catalog}.{schema}.questions_table` (main table for VS)
- `{catalog}.{schema}.aisynthesized_questions_table` (audit table)

---

### Notebook 03: Vector Search Index Creation

**File:** `03_VS_generation.py`

**Purpose:** Creates vector search index for autocomplete

| Parameter | Environment Variable | Default Value | Description |
|-----------|----------------------|---------------|-------------|
| `table_name` | `ETL_QUESTIONS_TABLE_NAME` | `questions_table` | Source questions table |
| `vs_endpoint_name` | `ETL_VS_ENDPOINT_NAME` | `genai_demo_endpoint` | Vector search endpoint name |
| Embedding Model | `ETL_EMBEDDING_MODEL` | `databricks-gte-large-en` | Embedding model endpoint |
| Pipeline Type | `ETL_PIPELINE_TYPE` | `Continuous` | Index sync mode (Continuous or Triggered) |

**Widget Parameters in Notebook:**
```python
dbutils.widgets.text("catalog_name", os.getenv("ETL_CATALOG_NAME", "yyang"))
dbutils.widgets.text("schema_name", os.getenv("ETL_SCHEMA_NAME", "csv_health"))
dbutils.widgets.text("table_name", os.getenv("ETL_QUESTIONS_TABLE_NAME", "questions_table"))
dbutils.widgets.text("vs_endpoint_name", os.getenv("ETL_VS_ENDPOINT_NAME", "genai_demo_endpoint"))
```

**Internal Variables (from environment):**
```python
embedding_model = os.getenv("ETL_EMBEDDING_MODEL", "databricks-gte-large-en")
pipeline_type = os.getenv("ETL_PIPELINE_TYPE", "Continuous")
```

**Output:**
- Vector Search Endpoint: `vs_endpoint_{vs_endpoint_name}` (lowercased, max 49 chars)
  - Example: `vs_endpoint_genai_demo_endpoint`
- Vector Search Index: `{catalog}.{schema}.questions_table_vs`
  - Example: `yyang.csv_health.questions_table_vs`

---

## How to Use

### Option 1: Using Environment Variables (Recommended for Local Development)

1. **Set environment variables in `.env`:**
   ```bash
   cp env.template .env
   ```

2. **Edit `.env` with your values:**
   ```bash
   export ETL_CATALOG_NAME=your_catalog
   export ETL_SCHEMA_NAME=your_schema
   export ETL_SOURCE_TABLE_NAME=your_source_table
   export ETL_LLM_ENDPOINT=databricks-llama-4-maverick
   # ... set other variables as needed
   ```

3. **Source the environment variables:**
   ```bash
   source .env
   ```

4. **Run notebooks in Databricks:**
   - They will automatically read from environment variables
   - Widget default values will use env vars if available

### Option 2: Using Notebook Widgets (Manual - Databricks UI)

1. **Open notebook in Databricks**
2. **Set widget values at the top:**
   - `catalog_name`: Your catalog
   - `schema_name`: Your schema
   - `table_name`: Your table
   - etc.
3. **Run all cells**

### Option 3: Using Databricks Workflows with app.yaml

Deployment configuration in `app.yaml` includes all ETL parameters:

```yaml
env:
  - name: 'ETL_CATALOG_NAME'
    value: 'yyang'
  - name: 'ETL_SCHEMA_NAME'
    value: 'csv_health'
  - name: 'ETL_SOURCE_TABLE_NAME'
    value: 'genie_example_data_apc'
  # ... more parameters ...
```

Create a workflow/job with parameters:

```json
{
  "tasks": [
    {
      "task_key": "01_enhance_metadata",
      "notebook_task": {
        "notebook_path": "/path/to/01_Table_MetaInfo_Update",
        "base_parameters": {}
      }
    },
    {
      "task_key": "02_synthesize_questions",
      "depends_on": [{"task_key": "01_enhance_metadata"}],
      "notebook_task": {
        "notebook_path": "/path/to/02_Synthesize_Questions",
        "base_parameters": {}
      }
    },
    {
      "task_key": "03_create_vs_index",
      "depends_on": [{"task_key": "02_synthesize_questions"}],
      "notebook_task": {
        "notebook_path": "/path/to/03_VS_generation",
        "base_parameters": {}
      }
    }
  ]
}
```

---

## Example: Running for a New Client

### Scenario: Create question index for "Howmet" client

1. **Update `.env` with new values:**
   ```bash
   ETL_CATALOG_NAME=production
   ETL_SCHEMA_NAME=howmet
   ETL_SOURCE_TABLE_NAME=rebate_data_howmet
   ETL_VS_ENDPOINT_NAME=howmet_poc
   ```

2. **Run Notebook 01 (01_Table_MetaInfo_Update.py):**
   - Input: `production.howmet.rebate_data_howmet`
   - Output: `production.howmet.rebate_data_howmet_ai_comment`

3. **Run Notebook 02 (02_Synthesize_Questions.py):**
   - Input: `production.howmet.rebate_data_howmet_ai_comment`
   - Output: `production.howmet.questions_table`

4. **Run Notebook 03 (03_VS_generation.py):**
   - Input: `production.howmet.questions_table`
   - Output: `production.howmet.questions_table_vs` (vector index)

5. **Update `.env` for app:**
   ```bash
   VECTOR_SEARCH_NAME=production.howmet.questions_table_vs
   ```

---

## Verification Steps

After running the pipeline, verify:

### 1. Check Tables Exist
```sql
-- Check AI-enhanced metadata table
SELECT * FROM {catalog}.{schema}.{source_table}_ai_comment LIMIT 10;

-- Check questions table
SELECT COUNT(*) FROM {catalog}.{schema}.questions_table;

-- Should match ETL_NUM_SYNTHETIC_QUESTIONS + seed questions count
```

### 2. Check Vector Search Index
```python
from databricks.vector_search.client import VectorSearchClient

vsc = VectorSearchClient()
index = vsc.get_index(f"{catalog}.{schema}.questions_table_vs")

# Check status
print(index.describe()['status']['detailed_state'])  # Should be "ONLINE..."

# Test similarity search
results = index.similarity_search(
    query_text="show me rebate data",
    columns=["query"],
    num_results=5
)
print(results)
```

### 3. Test in App
```bash
# Update VECTOR_SEARCH_NAME in .env with the new index
VECTOR_SEARCH_NAME={catalog}.{schema}.questions_table_vs

# Restart app
python app.py

# Open http://localhost:8000
# Type in search box - autocomplete should work
```

---

## Troubleshooting

### Issue: "Table not found"
**Solution:** Check catalog/schema names are correct and you have permissions

### Issue: "Vector search index not found"
**Solution:** 
- Verify index was created: Run notebook 03
- Check index status: Should be "ONLINE_CONTINUOUS_UPDATE"
- Wait 2-3 minutes for index to initialize

### Issue: "LLM endpoint not found"
**Solution:** Verify `ETL_LLM_ENDPOINT` points to a valid model serving endpoint

### Issue: "No questions generated"
**Solution:** 
- Check seed questions CSV exists at `ETL_SEED_QUESTIONS_PATH`
- Verify AI-enhanced table has valid data
- Increase `ETL_NUM_SYNTHETIC_QUESTIONS`

### Issue: Environment variables not being read
**Solution:** 
- Make sure to source `.env`: `source .env`
- Verify variables are exported: `export VAR_NAME=value`
- Check that notebook is running in same shell session

---

## Best Practices

1. **Use descriptive table names** that indicate the client/purpose
2. **Keep catalog/schema consistent** across all three notebooks
3. **Test with small `ETL_NUM_SYNTHETIC_QUESTIONS`** (e.g., 20) first
4. **Use `Continuous` pipeline type** for production vector search indexes
5. **Document any custom parameters** in your deployment config
6. **Version your environment configurations** in separate branches for different clients/environments
7. **Use `.gitignore`** to prevent committing `.env` files with sensitive information

---

## Implementation Changes (Python Conversion)

The ETL pipeline has been converted from Databricks notebooks (.ipynb) to Python scripts (.py) with the following improvements:

1. **Full parameterization:** All hardcoded values now use environment variables with sensible defaults
2. **Improved maintainability:** Python scripts are easier to version control and review
3. **Better integration:** Easier to integrate with CI/CD pipelines and scheduling systems
4. **Environment-aware:** Notebooks automatically read from `.env` or `app.yaml` configuration
5. **Consistent naming:** Parameters follow a consistent `ETL_*` naming convention

---

## References

- [Databricks Widgets Documentation](https://docs.databricks.com/notebooks/widgets.html)
- [Vector Search Documentation](https://docs.databricks.com/en/generative-ai/vector-search.html)
- [LLM Model Serving](https://docs.databricks.com/en/machine-learning/model-serving/index.html)
