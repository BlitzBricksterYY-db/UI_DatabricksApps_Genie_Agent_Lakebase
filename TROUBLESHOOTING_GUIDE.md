# 🛠️ Troubleshooting Guide - GenAI Data Assistant

## Quick Diagnosis Checklist

### ✓ Step 1: Enable Debug Mode

Add this to your `.env` file or set as environment variable:
```bash
DEBUG_MODE=true
```

This will show more detailed logging in the console and enable hot-reload.

### ✓ Step 2: Check Application Startup

Look for these messages in the terminal:
```
🐛 DEBUG_MODE enabled - Running with debug=True
 * Serving Dash app name="__main__"
 * Running on http://0.0.0.0:8000
```

If you don't see these, check the [Connection Issues](#connection-issues) section.

### ✓ Step 3: Verify Environment Variables

```bash
echo "GENIE_SPACE_ID: $GENIE_SPACE_ID"
echo "DATABRICKS_HOST: $DATABRICKS_HOST"
echo "DATABRICKS_TOKEN: ${DATABRICKS_TOKEN:0:10}..."
echo "VECTOR_SEARCH_NAME: $VECTOR_SEARCH_NAME"
```

All should be set. If not, see [Configuration Issues](#configuration-issues).

---

## Common Issues & Solutions

### Connection Issues

#### Issue: "Cannot connect to localhost:8000"

**Check 1: Is the app running?**
```bash
# You should see: Dash is running on http://0.0.0.0:8000
# If not, run: python app.py
```

**Check 2: Is port 8000 already in use?**
```bash
# Check if port is in use
lsof -i :8000

# Kill the process (get PID from above)
kill -9 <PID>

# Or use a different port
export PORT=8001
python app.py
```

**Check 3: Firewall/Network**
- Ensure your network allows localhost connections
- Try accessing from the same machine
- Check if antivirus is blocking the connection

---

### Configuration Issues

#### Issue: "GENIE_SPACE_ID not set"

**Solution:**
```bash
# Via command line
export GENIE_SPACE_ID='your-space-id'

# Via .env file
echo "GENIE_SPACE_ID=your-space-id" >> .env

# Verify
echo $GENIE_SPACE_ID
```

#### Issue: "Error connecting to Databricks" or "Authentication failed"

**Checklist:**
- ✓ `DATABRICKS_HOST` includes `https://` and ends with `/`
  - ❌ Wrong: `adb-123.azuredatabricks.net`
  - ✅ Correct: `https://adb-123.azuredatabricks.net/`
- ✓ `DATABRICKS_TOKEN` is not expired (try generating a new one)
- ✓ Token has proper permissions (can access Genie APIs)
- ✓ Internet connection to Databricks workspace is available

**To regenerate token:**
1. Go to your Databricks workspace
2. Click User profile (top right)
3. Select "User Settings"
4. Generate new Personal Access Token
5. Update your `.env` file

#### Issue: "Vector Search index not found"

**Checklist:**
- ✓ `VECTOR_SEARCH_NAME` exactly matches index name in Databricks
  - Check in Databricks UI: Workspace → your catalog → Vector Search
- ✓ Index status is `ONLINE_CONTINUOUS_UPDATE`
  - If `ONLINE` but not updating, restart the index
- ✓ You have read permissions on the index
- ✓ Index is in the same workspace as your token

---

### Feature-Specific Issues

#### Autocomplete Not Working

**Symptoms:**
- No suggestions appear when typing
- Suggestions appear but are irrelevant

**Diagnostics:**
```bash
# Check console for errors
# Should see: ✓ Autocomplete working
# Or error: ❌ Vector Search Error: ...
```

**Solutions:**
1. **Type at least 2 characters** - Autocomplete requires minimum length
2. **Wait for 300ms debounce** - There's a deliberate 0.3s delay for performance
3. **Check vector search connection:**
   ```bash
   # In Python
   from databricks.vector_search.client import VectorSearchClient
   client = VectorSearchClient()
   index = client.get_index(index_name="your-index-name")
   print(f"Index status: {index.describe().get('status')}")
   ```
4. **Verify index has data:**
   - Check Databricks that index is populated
   - Try re-creating the index if it's empty

#### Feedback Buttons Not Working

**Symptoms:**
- Buttons don't highlight when clicked
- Feedback not being submitted
- Error messages in browser console

**Diagnostics:**
```bash
# Check browser console (F12 → Console tab)
# Look for: 
# - ✓ Feedback submitted
# - ❌ Failed to submit feedback: ...
```

**Solutions:**
1. **Check message has IDs:**
   - Open browser DevTools (F12)
   - Go to Console tab
   - Type: `document.querySelector('[id*="message"]').innerHTML`
   - Should show feedback buttons
2. **Verify Genie API permissions:**
   - Feedback API requires space read/write access
   - Regenerate token if needed
3. **Check conversation is active:**
   - Must have sent at least one message
   - Feedback buttons should appear after AI response

#### Graph Creation Modal Issues

**Symptoms:**
- "Create Graph" button is disabled/greyed out
- Modal won't open when clicked
- Graph preview shows error

**Diagnostics:**
```bash
# Check if data is available
# Message should include: __INTERACTIVE_TABLE__
# Check console for: ✓ Data available for graphing
```

**Solutions:**
1. **Send a query that returns data:**
   - Must return tabular data (rows and columns)
   - Example: "Show me the top 10 rebate amounts"
2. **Ensure data is in correct format:**
   - Should be a table, not text
   - Check for: `__INTERACTIVE_TABLE__` marker in response
3. **Clear cache if stuck:**
   - Press F5 to reload page
   - Try a new query

#### Message Not Appearing in Chat

**Symptoms:**
- Console shows ✅ message received but UI is empty
- Message appears briefly then disappears
- Chat history shows conversation but message missing

**Diagnostics:**
```bash
# Check browser console
# Look for messages like:
# 🔍 Message structure: {...}
# 📊 Processing CSV attachment
# ✅ No rows returned
```

**Solutions:**
1. **Reload the page:** Press F5
2. **Check browser console for errors:** F12 → Console
3. **Try different query:**
   - Some queries might have rendering issues
   - Try a simpler query first
4. **Clear browser cache:**
   - Ctrl+Shift+Delete (or Cmd+Shift+Delete on Mac)
   - Select "Cached images and files"
   - Reload the page

---

## Zero-Row Response Scenarios

### Scenario 1: Query Returns 0 Rows

**Console Output:**
```
🔍 Number of attachments: 1
📊 Processing SQL query attachment
📊 Created DataFrame: shape=(0, 5), empty=True
✅ No rows returned - returning message
```

**User Sees:**
```
🔍 **SQL executed but 0 rows returned.** You might want to change 
your filter condition or query content.

<Show SQL>
SELECT * FROM products WHERE year = 2025 ...
</Show SQL>
```

**This is correct behavior.** No action needed.

---

### Scenario 2: Text-Only Response (No Data)

**Console Output:**
```
🔍 Number of attachments: 0
⚠️  No attachments - Pure text response from Genie
```

**User Sees:**
```
⚠️ **No Data Returned by Genie.** This is a text-only response.

Rebate analysis is the process of reviewing pharmaceutical rebate 
agreements to identify potential cost savings...
```

**This is correct behavior.** Some queries return explanatory text instead of data. No action needed.

---

### Scenario 3: Data Query Returns Results

**Console Output:**
```
🔍 Number of attachments: 1
📊 Processing SQL query attachment
📊 Created DataFrame: shape=(47, 5), empty=False
→ Creates interactive table
```

**User Sees:**
```
Found 47 products sold in Q1

[Interactive Data Table with sorting/filtering]

⬇️ Download CSV    [Feedback Buttons]
```

**This is correct behavior.** Data table displays normally.

---

## Advanced Debugging

### Enable Maximum Logging

Create a `.env` file with:
```bash
DEBUG_MODE=true
DATABRICKS_HOST=https://your-host.azuredatabricks.net/
DATABRICKS_TOKEN=your-token
GENIE_SPACE_ID=your-space-id
VECTOR_SEARCH_NAME=your-index-name
```

Then run:
```bash
source .venv/bin/activate && \
source .env && \
python app.py
```

### Monitor Console Output

Key debug messages to look for:
- `🐛 DEBUG_MODE enabled` - Debug mode is active
- `🆕 Starting new conversation` - New chat started
- `🔄 Continuing conversation` - Chat continued with same ID
- `📡 Sending message to existing conversation` - Message sent to Genie
- `✅ Message sent successfully` - API call successful
- `❌ Error` - Something went wrong (check the error message)

### Browser Developer Tools

**Keyboard Shortcuts:**
- Windows/Linux: `F12` or `Ctrl+Shift+I`
- Mac: `Cmd+Option+I`

**Tabs to Check:**
1. **Console** - Look for JavaScript errors (red messages)
2. **Network** - See API calls to Databricks
3. **Application** - Check browser storage (cookies, local storage)
4. **Elements** - Inspect HTML structure of messages

---

## Performance Issues

### Application Running Slowly

**Checklist:**
1. Check network connectivity to Databricks
   ```bash
   ping adb-xxx.azuredatabricks.net
   ```
2. Check Databricks workspace status
3. Monitor concurrent requests - app may have rate limits
4. Review debug logs for bottlenecks

### Autocomplete Slow

**Causes:**
- Network latency to Databricks
- Large vector search index
- Concurrent users

**Solutions:**
- Increase debounce delay (edit in `DatabricksChatbot.py`):
   ```python
  self.autocomplete_debounce_delay = 0.5  # 500ms instead of 300ms
  ```

### Graph Creation Slow

**Causes:**
- Large dataset
- Complex chart type

**Solutions:**
- Limit data returned (modify query)
- Try simpler chart types first (line, bar vs. heatmap)

---

## Module & Dependency Issues

#### ModuleNotFoundError: No module named 'X'

**Solution:**
```bash
# Activate virtual environment
source .venv/bin/activate

# Reinstall requirements
pip install -r requirements.txt

# Verify specific modules
python -c "import dash; print('✓ Dash OK')"
python -c "import plotly; print('✓ Plotly OK')"
python -c "from databricks.vector_search.client import VectorSearchClient; print('✓ Vector Search OK')"
```

#### ImportError: Cannot import from 'X'

**Solution:**
```bash
# Check you're in virtual environment
which python  # Should show .venv/bin/python

# If not:
source .venv/bin/activate

# Update pip
pip install --upgrade pip

# Reinstall all packages
pip install -r requirements.txt --force-reinstall
   ```

---

## Still Having Issues?

### Collect Debug Information

When reporting issues, provide:
1. **Console output** (first 50 lines when app starts)
2. **Error message** (complete error text)
3. **Steps to reproduce** (what query did you run?)
4. **Browser console errors** (F12 → Console)
5. **Environment:**
   ```bash
   python --version
   pip list | grep -E "dash|plotly|databricks"
   ```

### Check Status Pages

- [Databricks Status](https://status.databricks.com) - Check if platform is up
- Your workspace health - Check in Databricks UI for warnings

### Reset Application

If everything is misconfigured:
```bash
# Clear all state
rm -rf .venv
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Recreate .env
cp env.template .env
# Edit .env with correct values

# Start fresh
python app.py
```

---

## Success Indicators

✅ **Application is working correctly when you see:**
- [ ] `🐛 DEBUG_MODE enabled - Running with debug=True`
- [ ] `Dash is running on http://0.0.0.0:8000`
- [ ] Page loads in browser without errors
- [ ] Can type in chat input
- [ ] Autocomplete suggestions appear after typing 2+ characters
- [ ] Can send a message and receive a response
- [ ] Response displays in chat history
- [ ] Feedback buttons appear under each response
- [ ] Can download data as CSV
- [ ] Graph creation modal opens when data is available

