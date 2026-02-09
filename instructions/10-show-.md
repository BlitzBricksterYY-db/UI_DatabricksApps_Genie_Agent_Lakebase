include the SQL execution result summaries from Genie endpoint in the UI by referencing below code snippet. Follow your own logic to implement this into current codebase.

```
import time, requests

host = "https://<DATABRICKS_INSTANCE>"
space_id = "<SPACE_ID>"
token = "<TOKEN>"
conversation_id = "<CONVERSATION_ID>"
message_id = "<MESSAGE_ID>"

def get_message():
    url = f"{host}/api/2.0/genie/spaces/{space_id}/conversations/{conversation_id}/messages/{message_id}"
    r = requests.get(url, headers={"Authorization": f"Bearer {token}"})
    r.raise_for_status()
    return r.json()

# Poll until COMPLETED
for _ in range(120):  # ~10 minutes max, 5s interval
    msg = get_message()
    if msg.get("status") == "COMPLETED":
        # Extract the summary text
        attachments = msg.get("attachments") or []
        summaries = [a.get("text") for a in attachments if a.get("text")]
        print("\n\n".join(summaries))
        break
    time.sleep(5)
```

---

# Feature 10: SQL Execution Result Summaries Implementation ✅ COMPLETE

## What Was Implemented

Added support for displaying SQL execution result summaries from the Genie API in the user interface. These summaries are extracted from attachment text fields and displayed before tables and query results.

**File Modified**: `genie_api_utils.py`

## How It Works

### 1. New Method: `_extract_sql_summaries()`
```python
def _extract_sql_summaries(self, attachments: list) -> list:
    """
    Extract SQL execution result summaries from attachment text fields.
    Genie API provides these summaries in the attachment text field.
    
    Returns:
        list: List of summary texts extracted from attachments
    """
```

**What it does:**
- Iterates through all attachments
- Checks for `text` field in each attachment
- Handles both string and dict formats
- Returns list of summary texts
- Logs each summary for debugging

### 2. Integration into `_extract()` Method

At the beginning of message extraction:
```python
# Extract SQL execution result summaries from attachments (Feature 10)
summaries = self._extract_sql_summaries(attachments)
summaries_text = "\n\n".join(summaries) if summaries else ""
```

Then prepended to all data responses:
- **CSV attachments** (with and without data)
- **SQL query attachments** (with and without data)
- **Error cases**

## Display Order

The UI now displays messages in this order:
1. **SQL Execution Summaries** ← NEW (from attachment text fields)
2. Genie Message Content (from `msg.get("content")`)
3. Query Description
4. Interactive Table / 0 Rows Message
5. Expandable SQL Query Section

## Example Response Flow

```
User Query: "Show top 5 products sold in Q1"
    ↓
Genie Response with Attachments:
  {
    "content": "Here are the top products...",
    "attachments": [
      {
        "text": "Query returned 5 rows with 3 columns",  ← Summary
        "query": {...},
        "attachment_id": "..."
      }
    ]
  }
    ↓
UI Display:
  1. Query returned 5 rows with 3 columns          (Summary)
  2. Here are the top products...                 (Message)
  3. Top Products in Q1                           (Description)
  4. [Interactive Data Table]                     (Data)
  5. <Show SQL>                                   (Query)
```

## Code Changes Summary

### Lines Modified:
- **Line 144-146**: Extract summaries at start of `_extract()`
- **Line 165, 167**: CSV attachment responses with summaries
- **Line 200**: Missing IDs case with summaries
- **Line 260**: No tabular data case with summaries
- **Line 271**: Zero rows case with summaries
- **Line 289**: Main table return with summaries
- **Line 301**: Error handling with summaries

### New Method Added:
- **Lines 418-445**: `_extract_sql_summaries()` method

## Error Handling

The implementation safely handles:
- Missing `text` field in attachments
- Both string and dict formats for text field
- Empty or whitespace-only summaries (filtered out)
- No attachments at all (summaries_text = "")

## Backward Compatibility

✅ **Fully backward compatible**
- Falls back gracefully if no summaries exist
- Doesn't break existing data display
- All existing test cases still work
- No breaking changes to API

## User Experience Improvements

1. **Better Context**: Users see query execution summaries
2. **Clearer Intent**: Summaries explain what the query did
3. **Improved Flow**: Summary → Message → Data → SQL
4. **Debugging**: Console logs show extracted summaries

## Testing Recommendations

Test with queries that return:
1. Data with summaries
2. Data without summaries (backward compatibility)
3. Zero rows with summaries
4. Error cases with summaries
5. Multiple attachments with different summary formats
