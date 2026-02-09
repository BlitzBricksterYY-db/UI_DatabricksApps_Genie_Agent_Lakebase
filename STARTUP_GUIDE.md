# 🚀 Startup Guide - Your Organization GenAI Rebate Assistant

## Quick Start (Recommended)

### 1. Activate Virtual Environment
```bash
cd /Users/yang.yang/Documents/genai-data-assistant
source .venv/bin/activate
```

### 2. Set Environment Variables

**Option A: Via Command Line (Temporary)**
```bash
export GENIE_SPACE_ID='your-genie-space-id'
export DATABRICKS_HOST='https://your-databricks-host.azuredatabricks.net/'
export DATABRICKS_TOKEN='your-databricks-token'
export VECTOR_SEARCH_NAME='your.vector.search.index.name'
export DEBUG_MODE='true'
export PORT='8000'
```

**Option B: Via .env File (Permanent)**
```bash
# Check if .env exists
cat .env

# If not, create it
cat > .env << 'ENVFILE'
GENIE_SPACE_ID=your-genie-space-id
DATABRICKS_HOST=https://your-databricks-host.azuredatabricks.net/
DATABRICKS_TOKEN=your-databricks-token
VECTOR_SEARCH_NAME=your.vector.search.index.name
DEBUG_MODE=true
PORT=8000
ENVFILE
```

### 3. Start the Application
```bash
python app.py
```

### 4. Open in Browser
- **URL**: http://localhost:8000
- **Expected Output in Terminal**: 🐛 DEBUG_MODE enabled - Running with debug=True

---

## Troubleshooting

### Issue: "Cannot connect to localhost:8000"

**Check 1: Is the app running?**
- You should see output like: `Dash is running on http://0.0.0.0:8000`
- Look for any error messages in the terminal

**Check 2: Is environment configured?**
```bash
# Verify all required variables are set
echo "GENIE_SPACE_ID: $GENIE_SPACE_ID"
echo "DATABRICKS_HOST: $DATABRICKS_HOST"
echo "DATABRICKS_TOKEN: ${DATABRICKS_TOKEN:0:10}..."
echo "VECTOR_SEARCH_NAME: $VECTOR_SEARCH_NAME"
```

**Check 3: Is port 8000 already in use?**
```bash
# Check if port 8000 is in use
lsof -i :8000

# If port is in use, kill it
kill -9 <PID>

# Or use a different port
export PORT=8001
python app.py
```

**Check 4: Verify dependencies**
```bash
# Make sure you're in the virtual environment
which python  # Should show .venv/bin/python

# Test imports
python -c "import dash; print('✓ Dash OK')"
python -c "import plotly; print('✓ Plotly OK')"
python -c "from databricks.vector_search.client import VectorSearchClient; print('✓ Vector Search OK')"
```

### Issue: "ModuleNotFoundError: No module named 'X'"

**Solution:**
```bash
# Make sure virtual environment is activated
source .venv/bin/activate

# Reinstall requirements
pip install -r requirements.txt
```

### Issue: "Error connecting to Databricks"

**Check these:**
- Verify `DATABRICKS_HOST` includes `https://` and ends with `/`
- Verify `DATABRICKS_TOKEN` is not expired (try generating a new one)
- Verify `GENIE_SPACE_ID` is correct
- Check internet connection to Databricks workspace
- Look for API error messages in the terminal

### Issue: "Vector Search index not found"

**Check:**
- Verify `VECTOR_SEARCH_NAME` exactly matches the index name in Databricks
- Verify the index is in `ONLINE_CONTINUOUS_UPDATE` status
- Enable DEBUG_MODE to see detailed error messages

---

## Complete Startup Command (All-in-One)

Copy and run this entire command:

```bash
cd /Users/yang.yang/Documents/genai-data-assistant && \
source .venv/bin/activate && \
export GENIE_SPACE_ID='your-genie-space-id' && \
export DATABRICKS_HOST='https://your-databricks-host.azuredatabricks.net/' && \
export DATABRICKS_TOKEN='your-databricks-token' && \
export VECTOR_SEARCH_NAME='your.vector.search.index.name' && \
export DEBUG_MODE='true' && \
export PORT='8000' && \
python app.py
```

Then open: **http://localhost:8000**

---

## Debug Information

### Enable Maximum Debugging
```bash
export DEBUG_MODE='true'
python app.py
```

This will:
- Print `🐛 DEBUG_MODE enabled - Running with debug=True` on startup
- Enable hot-reload (changes auto-reload)
- Show detailed errors in browser console
- Enable verbose logging

### View Application Logs
Terminal output will show all requests and operations. Example:
```
🐛 DEBUG_MODE enabled - Running with debug=True
 * Serving Dash app name="__main__"
 * Environment: production
 * Debug mode: on
 * Running on http://0.0.0.0:8000
```

### Browser Console
Open browser DevTools (F12 or Right-click → Inspect):
- Go to **Console** tab
- Look for any JavaScript errors
- Check **Network** tab to see API calls to Databricks

---

## Common Error Messages & Solutions

| Error | Cause | Solution |
|-------|-------|----------|
| `Connection refused` | App not running | Run `python app.py` |
| `Port 8000 already in use` | Another process using port | Use different port: `export PORT=8001` |
| `GENIE_SPACE_ID not set` | Missing env var | Set: `export GENIE_SPACE_ID='...'` |
| `Vector search failed` | Wrong index name | Verify `VECTOR_SEARCH_NAME` |
| `Genie API error` | Invalid credentials | Check `DATABRICKS_TOKEN` |

---

## Tips

✅ Always activate virtual environment first:
```bash
source .venv/bin/activate
```

✅ Keep a terminal window open to see logs while testing

✅ Use DEBUG_MODE for development:
```bash
export DEBUG_MODE='true'
```

✅ To restart: Press `Ctrl+C`, then run `python app.py` again

