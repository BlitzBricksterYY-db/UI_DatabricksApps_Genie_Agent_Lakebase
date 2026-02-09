"""
Databricks Genie Conversation API helper
Official reference: https://docs.databricks.com/en/genie/reference/rest.html
Expected fields in messages: answer, content, attachments.csv, attachments.text
"""

import os
import time
import io
import requests
import pandas as pd
import locale
import re
import json
from typing import Dict, Any
import html
from databricks.sdk import WorkspaceClient


class GenieConversationClient:
    def __init__(self, auth_mode: str = "system") -> None:
        self.space_id = os.environ["GENIE_SPACE_ID"]
        self.base_url = os.environ["DATABRICKS_HOST"].rstrip("/")  # injected by Apps :llmCitationRef[2]
        self.current_conversation_id = None
        self.current_message_id = None

        if auth_mode == "system":
            self.wc = WorkspaceClient()  # uses app SP via env: CLIENT_ID/SECRET :llmCitationRef[3]
            self.headers = self.wc.config.authenticate()  # e.g., {"Authorization": "Bearer <token>"} :llmCitationRef[4]
        else:
            raise ValueError("Unsupported auth_mode; use 'system' or see OBO example below")

        if not all([self.space_id, self.base_url, self.headers.get("Authorization")]):
            raise RuntimeError("🚨 Missing Genie config: Check GENIE_SPACE_ID, DATABRICKS_HOST, app auth")

    def _refresh_auth(self) -> None:
        """Refresh the authentication token when it expires."""
        print("🔄 Refreshing authentication token...")
        self.headers = self.wc.config.authenticate()
        print("✅ Authentication token refreshed")

    def _make_request(self, method: str, url: str, **kwargs) -> requests.Response:
        """
        Make an HTTP request with automatic token refresh on 403 errors.
        
        Args:
            method: HTTP method ('get', 'post', etc.)
            url: Request URL
            **kwargs: Additional arguments to pass to requests method
            
        Returns:
            Response object
        """
        max_retries = 1
        for attempt in range(max_retries + 1):
            try:
                resp = getattr(requests, method.lower())(url, headers=self.headers, **kwargs)
                
                # If we get a 403, refresh token and retry
                if resp.status_code == 403:
                    if attempt < max_retries:
                        print(f"⚠️ Got 403 Forbidden (attempt {attempt + 1}), refreshing token...")
                        self._refresh_auth()
                        continue
                    else:
                        # Last attempt - refresh anyway for next time, but return the error
                        print(f"⚠️ Got 403 Forbidden on final attempt, refreshing token for future requests...")
                        self._refresh_auth()
                
                return resp
            except Exception as e:
                if attempt < max_retries:
                    print(f"⚠️ Request failed (attempt {attempt + 1}), refreshing token and retrying...")
                    self._refresh_auth()
                    continue
                raise

    def ask(self, prompt: str, timeout_s: int = 120, conversation_id: str = None) -> tuple[str, str]:
        """
        Ask a question to Genie and return both the response and message ID.
        
        Returns:
            tuple[str, str]: (response_content, message_id)
        """
        try:
            if conversation_id and self.current_conversation_id:
                # Continue existing conversation
                print(f"🔄 Continuing conversation: {conversation_id}")
                conv_id, msg_id = self._continue_conversation(prompt, conversation_id)
            else:
                # Start new conversation
                print("🆕 Starting new conversation")
                conv_id, msg_id = self._start_conversation(prompt)
                self.current_conversation_id = conv_id
            
            self.current_message_id = msg_id
            response = self._poll_until_complete(conv_id, msg_id, timeout_s)
            return response, msg_id
        except Exception as e:
            print(f"❌ Error in ask method: {e}")
            return f"❌ Genie request failed: {type(e).__name__}: {e}", None

    def _continue_conversation(self, prompt: str, conversation_id: str) -> tuple[str, str]:
        """Continue an existing conversation by sending a new message."""
        try:
            url = f"{self.base_url}/api/2.0/genie/spaces/{self.space_id}/conversations/{conversation_id}/messages"
            print(f"📡 Sending message to existing conversation: {url}")
            resp = self._make_request("post", url, json={"content": prompt}, timeout=30)
            resp.raise_for_status()
            j = resp.json()

            # Debug: Log the response structure
            print(f"🔍 API Response structure: {list(j.keys())}")

            # Handle both nested and flat response structures
            msg_id = j.get("message", {}).get("id") or j.get("message_id") or j.get("id")
            if not msg_id:
                raise ValueError(f"Invalid response, missing message ID: {j}")

            print(f"✅ Message sent successfully, message ID: {msg_id}")
            return conversation_id, msg_id
        except Exception as e:
            print(f"❌ Error continuing conversation: {e}")
            # Fallback to starting new conversation if continuing fails
            print("🔄 Falling back to new conversation")
            return self._start_conversation(prompt)

    def _start_conversation(self, prompt: str) -> tuple[str, str]:
        url = f"{self.base_url}/api/2.0/genie/spaces/{self.space_id}/start-conversation"
        resp = self._make_request("post", url, json={"content": prompt}, timeout=30)
        resp.raise_for_status()
        j = resp.json()

        # Debug: Log the response structure
        print(f"🔍 API Response structure: {list(j.keys())}")

        # Handle both nested and flat response structures
        conv_id = j.get("conversation", {}).get("id") or j.get("conversation_id") or j.get("id")
        msg_id = j.get("message", {}).get("id") or j.get("message_id") or j.get("id")
        if not conv_id or not msg_id:
            raise ValueError(f"Invalid response, missing IDs: {j}")

        return conv_id, msg_id

    def _poll_until_complete(self, conv_id: str, msg_id: str, timeout: int) -> str:
        url = (
            f"{self.base_url}/api/2.0/genie/spaces/{self.space_id}"
            f"/conversations/{conv_id}/messages/{msg_id}"
        )
        start = time.time()
        while time.time() - start < timeout:
            resp = self._make_request("get", url, timeout=30)
            resp.raise_for_status()
            msg = resp.json()

            status = msg.get("status")
            if status == "COMPLETED":
                return self._extract(msg)
            if status == "FAILED":
                return f"❌ Genie failed: {msg.get('error','unknown')}"

            time.sleep(5)

        return "⏰ Timeout – Genie took too long"

    def _extract(self, msg: Dict[str, Any]) -> str:
        """
        Pull out Genie's reply with improved attachment processing:
          1) Collect text summaries from all attachments first
          2) Process SQL query attachments → fetch /query-result, parse JSON_ARRAY properly
          3) Process inline CSV attachments
          4) Combine text summaries with data tables when both exist
          5) Return text-only if no data attachments found
          6) Fallback to answer/content
        """
        # Debug: Log the message structure to understand what we're receiving
        print(f"🔍 Message structure: {list(msg.keys()) if msg else 'EMPTY MESSAGE'}")
        print(f"🔍 Message content: {msg.get('content', 'NO CONTENT')[:100] if msg else 'NO MESSAGE'}")
        
        if not msg:
            return "❌ No message data received from Genie"
        
        # Debug: Print attachment info
        attachments = msg.get("attachments", []) or []
        print(f"🔍 Number of attachments: {len(attachments)}")
        for i, att in enumerate(attachments):
            print(f"   Attachment {i}: {list(att.keys())}")

        # Extract SQL execution result summaries from attachments (Feature 10)
        summaries = self._extract_sql_summaries(attachments)
        summaries_text = "\n\n".join(summaries) if summaries else ""

        # Extract suggested follow-up questions from attachments
        suggested_questions = self._extract_suggested_questions(attachments)

        # STEP 1: Don't collect text summaries separately - we already have them in summaries_text
        # This prevents duplication since _extract_sql_summaries already extracts all text attachments
        print(f"📝 Using SQL summaries: {bool(summaries_text)}")

        # STEP 2: Process inline CSV attachments (small tables)
        for att in msg.get("attachments", []) or []:
            csv_att = att.get("csv")
            if csv_att:
                print(f"📊 Processing CSV attachment")
                df = pd.read_csv(io.StringIO(csv_att))
                # Check if the dataframe is empty
                if df.empty or len(df) == 0:
                    print("✅ CSV attachment returned 0 rows")
                    summary_part = f"{summaries_text}\n\n" if summaries_text else ""
                    result = f"{summary_part}🔍 **SQL executed but 0 rows returned.** You might want to change your filter condition or query content."
                    return self._add_suggested_questions_marker(result, suggested_questions)
                
                # Combine summary with table data (no duplication)
                summary_part = f"{summaries_text}\n\n" if summaries_text else ""
                result = f"{summary_part}{self._df_to_interactive_table(df)}"
                return self._add_suggested_questions_marker(result, suggested_questions)

        # STEP 3: Process SQL query attachments
        for att in msg.get("attachments", []) or []:
            q = att.get("query")
            if not q:
                continue
            
            print(f"🔍 Processing SQL query attachment")

            desc = q.get("description", "").strip()
            sql = q.get("query", "").strip()

            # Format SQL query to preserve readability
            formatted_sql = self._format_sql_query(sql)
            formatted_sql = html.escape(formatted_sql)
            
            # Note: We don't extract msg_content (user's question) as it's redundant
            print(f"📝 Processing query attachment with desc: {desc[:50] if desc else 'NONE'}...")

            # call the query-result endpoint
            conv = msg.get("conversation_id") or msg.get("conversation", {}).get("id")
            mid = msg.get("id") or msg.get("message_id")
            aid = att.get("attachment_id")
            
            if not all([conv, mid, aid]):
                print(f"⚠️ Missing required IDs: conv={conv}, mid={mid}, aid={aid}")
                # Return just the description and SQL if we can't fetch results
                sql_toggle = (
                    f"<details><summary>Show SQL</summary>"
                    f"<pre><code>{formatted_sql}</code></pre></details>"
                    if formatted_sql else ""
                )
                # Order: interpreted query (desc) → summary
                desc_part = f"{desc}\n\n" if desc else ""
                summary_part = f"{summaries_text}\n\n" if summaries_text else ""
                result = f"{desc_part}{summary_part}{sql_toggle}"
                return self._add_suggested_questions_marker(result, suggested_questions)
            
            try:
                url = (
                    f"{self.base_url}/api/2.0/genie/spaces/{self.space_id}"
                    f"/conversations/{conv}/messages/{mid}"
                    f"/attachments/{aid}/query-result"
                )
                resp = self._make_request("get", url, timeout=60)
                resp.raise_for_status()
                payload = resp.json()

                # unwrap if it's wrapped
                j = payload.get("statement_response", payload)

                # A) JSON_ARRAY via manifest/result
                if "manifest" in j and "result" in j:
                    cols_spec = j["manifest"]["schema"]["columns"]
                    cols = (
                        [c["name"] for c in cols_spec]
                        if isinstance(cols_spec, list)
                        else [cols_spec["name"]]
                    )
                    rows = j["result"].get("data_array", [])
                    # if rows is one row: wrap it; if it's list-of-lists, use directly
                    # if rows is empty, keep it empty (don't wrap the empty list)
                    if rows:
                        data_rows = rows if isinstance(rows[0], (list, tuple)) else [rows]
                    else:
                        data_rows = []
                    df = pd.DataFrame(data_rows, columns=cols)
                    print(f"📊 Created DataFrame from manifest result: shape={df.shape}, empty={df.empty}")

                # B) Legacy schema & data_array
                elif "schema" in j and "data_array" in j:
                    cols_spec = j["schema"]["columns"]
                    cols = (
                        [c["name"] for c in cols_spec]
                        if isinstance(cols_spec, list)
                        else [cols_spec["name"]]
                    )
                    df = pd.DataFrame([j["data_array"]], columns=cols)
                    print(f"📊 Created DataFrame from legacy schema: shape={df.shape}, empty={df.empty}")

                # C) CSV under 'content'
                elif isinstance(j.get("content"), str):
                    df = pd.read_csv(io.StringIO(j["content"]))

                else:
                    # no tabular data: just return the description and SQL
                    sql_toggle = (
                        f"<details><summary>Show SQL</summary>"
                        f"<pre><code>{formatted_sql}</code></pre></details>"
                        if formatted_sql else ""
                    )
                    # Order: interpreted query (desc) → summary
                    desc_part = f"{desc}\n\n" if desc else ""
                    summary_part = f"{summaries_text}\n\n" if summaries_text else ""
                    result = f"{desc_part}{summary_part}{sql_toggle}"
                    return self._add_suggested_questions_marker(result, suggested_questions)

                # Check if DataFrame is empty (0 rows returned)
                if df.empty or len(df) == 0:
                    # Return a special message for no rows returned
                    no_rows_message = "🔍 **SQL executed but 0 rows returned.** You might want to change your filter condition or query content."
                    sql_toggle = (
                        f"<details><summary>Show SQL</summary>"
                        f"<pre><code>{formatted_sql}</code></pre></details>"
                        if formatted_sql else ""
                    )
                    # Order: interpreted query (desc) → summary → no rows message
                    desc_part = f"{desc}\n\n" if desc else ""
                    summary_part = f"{summaries_text}\n\n" if summaries_text else ""
                    result = f"{desc_part}{summary_part}{no_rows_message}\n\n{sql_toggle}"
                    print(f"✅ No rows returned - returning message: {result[:100]}...")
                    return self._add_suggested_questions_marker(result, suggested_questions)

                table_data = self._df_to_interactive_table(df)
                sql_toggle = (
                    f"<details><summary>Show SQL</summary>"
                    f"<pre><code>{formatted_sql}</code></pre></details>"
                    if formatted_sql else ""
                )
                # Order: interpreted query (desc) → summary → table
                desc_part = f"{desc}\n\n" if desc else ""
                summary_part = f"{summaries_text}\n\n" if summaries_text else ""
                print(f"📊 Returning table with summary: {bool(summaries_text)}, desc: {bool(desc)}")
                result = f"{desc_part}{summary_part}{table_data}\n\n{sql_toggle}"
                return self._add_suggested_questions_marker(result, suggested_questions)
                
            except Exception as e:
                print(f"⚠️ Error fetching query results: {e}")
                # Return just the description and SQL if fetching results fails
                sql_toggle = (
                    f"<details><summary>Show SQL</summary>"
                    f"<pre><code>{formatted_sql}</code></pre></details>"
                    if formatted_sql else ""
                )
                # Order: interpreted query (desc) → summary
                desc_part = f"{desc}\n\n" if desc else ""
                summary_part = f"{summaries_text}\n\n" if summaries_text else ""
                result = f"{desc_part}{summary_part}{sql_toggle}"
                return self._add_suggested_questions_marker(result, suggested_questions)

        # STEP 4: If we have summaries but found no data attachments, return them
        if summaries_text:
            print(f"📝 Returning text-only response (no data attachments found)")
            return self._add_suggested_questions_marker(summaries_text, suggested_questions)
        
        # STEP 5: Final fallback to simple answer/content
        for key in ("answer", "content"):
            if msg.get(key):
                # Check if we have no attachments - indicate to user that no data was returned
                attachments = msg.get("attachments", []) or []
                if len(attachments) == 0:
                    print(f"⚠️  No attachments - Pure text response from Genie")
                    content = str(msg[key])
                    warning_message = "⚠️ **No Data Returned by Genie.** This is a text-only response."
                    result = f"{warning_message}\n\n{content}"
                    return self._add_suggested_questions_marker(result, suggested_questions)
                result = str(msg[key])
                return self._add_suggested_questions_marker(result, suggested_questions)

        return self._add_suggested_questions_marker("✅ Genie completed but sent no usable answer.", suggested_questions)

    def _format_sql_query(self, sql: str) -> str:
        """
        Format SQL query to improve readability by adding line breaks and proper indentation.
        """
        if not sql:
            return ""
        
        # Common SQL keywords to add line breaks before
        keywords = [
            'SELECT', 'FROM', 'WHERE', 'GROUP BY', 'HAVING', 'ORDER BY', 'LIMIT',
            'JOIN', 'LEFT JOIN', 'RIGHT JOIN', 'INNER JOIN', 'OUTER JOIN',
            'UNION', 'UNION ALL', 'INTERSECT', 'EXCEPT',
            'WITH', 'AS', 'ON', 'AND', 'OR', 'IN', 'NOT IN',
            'CASE', 'WHEN', 'THEN', 'ELSE', 'END'
        ]
        
        # Add line breaks before keywords (case insensitive)
        formatted = sql
        for keyword in keywords:
            # Use regex to match whole words only
            pattern = rf'\b{re.escape(keyword)}\b'
            formatted = re.sub(pattern, f'\n{keyword}', formatted, flags=re.IGNORECASE)
        
        # Clean up multiple consecutive line breaks
        formatted = re.sub(r'\n\s*\n', '\n', formatted)
        
        # Add proper indentation for common clauses
        lines = formatted.split('\n')
        indented_lines = []
        indent_level = 0
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Decrease indent for certain keywords
            if line.upper().startswith(('FROM', 'WHERE', 'GROUP BY', 'HAVING', 'ORDER BY', 'LIMIT')):
                indent_level = max(0, indent_level - 1)
            
            # Add indentation
            indented_line = '  ' * indent_level + line
            indented_lines.append(indented_line)
            
            # Increase indent for certain keywords
            if line.upper().startswith(('SELECT', 'WITH')):
                indent_level += 1
            elif line.upper().startswith(('JOIN', 'LEFT JOIN', 'RIGHT JOIN', 'INNER JOIN', 'OUTER JOIN')):
                indent_level += 1
        
        return '\n'.join(indented_lines)

    def _df_to_interactive_table(self, df: pd.DataFrame) -> str:
        """
        Convert DataFrame to a special format that can be rendered as an interactive Dash table.
        Returns a string with a special marker that the chatbot can recognize.
        """
        # Set locale for proper number formatting
        try:
            locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')
        except locale.Error:
            try:
                locale.setlocale(locale.LC_ALL, 'en_US')
            except locale.Error:
                try:
                    # Try common alternatives
                    locale.setlocale(locale.LC_ALL, 'C.UTF-8')
                except locale.Error:
                    try:
                        locale.setlocale(locale.LC_ALL, 'C')
                    except locale.Error:
                        # Fallback to default locale if none are available
                        pass
        
        # Create a copy to avoid modifying the original DataFrame
        df_formatted = df.copy()
        
        # Convert and round numeric columns but don't format them yet
        # We'll let the DataTable handle the formatting to preserve sorting
        for col in df_formatted.columns:
            try:
                # Check if column can be converted to numeric
                if pd.api.types.is_numeric_dtype(df_formatted[col]) or df_formatted[col].dtype == 'object':
                    # Convert to numeric, handling any non-numeric values
                    numeric_series = pd.to_numeric(df_formatted[col], errors='coerce')
                    
                    # Only process if the column has numeric data
                    if not numeric_series.isna().all():
                        # Store the numeric values as-is without rounding
                        df_formatted[col] = numeric_series
                        
            except (ValueError, TypeError, Exception):
                # Column cannot be converted to numeric, keep as is
                pass
        
        # Create a special marker format that the chatbot can recognize
        table_json = df_formatted.to_json(orient='records', date_format='iso')
        return f"__INTERACTIVE_TABLE__{table_json}__END_TABLE__"

    def _extract_sql_summaries(self, attachments: list) -> list:
        """
        Extract SQL execution result summaries from attachment text fields.
        Genie API provides these summaries in the attachment text field.
        
        Returns:
            list: List of summary texts extracted from attachments
        """
        summaries = []
        
        for att in attachments or []:
            # Check for text field that contains summary information
            text_field = att.get("text")
            
            if text_field:
                # Handle both string and dict formats
                if isinstance(text_field, dict):
                    # If it's a dict, try to extract content
                    summary_text = text_field.get("content") or str(text_field)
                else:
                    # If it's a string, use it directly
                    summary_text = str(text_field)
                
                if summary_text.strip():
                    print(f"📝 Extracted SQL execution summary: {summary_text[:100]}...")
                    summaries.append(summary_text)
        
        return summaries

    def _add_suggested_questions_marker(self, response: str, suggested_questions: list) -> str:
        """
        Add suggested questions marker to the response if questions exist.
        
        Args:
            response: The response string to append questions to
            suggested_questions: List of suggested question strings
            
        Returns:
            str: Response with suggested questions marker appended
        """
        if suggested_questions:
            questions_marker = f"__SUGGESTED_QUESTIONS__{json.dumps(suggested_questions)}__END_QUESTIONS__"
            return f"{response}\n\n{questions_marker}"
        return response

    def _extract_suggested_questions(self, attachments: list) -> list:
        """
        Extract suggested follow-up questions from Genie attachments.
        
        Genie may return suggested questions in attachments with specific fields.
        Common patterns:
        - attachment with 'suggested_questions' field
        - attachment with type/attachment_id indicating questions
        
        Returns:
            list: List of suggested question strings
        """
        suggested_questions = []
        
        for i, att in enumerate(attachments or []):
            # Check for suggested_questions field
            if 'suggested_questions' in att:
                questions_data = att.get('suggested_questions')
                
                # Handle dict format with 'questions' key
                if isinstance(questions_data, dict):
                    questions_list = questions_data.get('questions', [])
                    if isinstance(questions_list, list):
                        suggested_questions.extend([q for q in questions_list if q and isinstance(q, str)])
                # Handle direct list format
                elif isinstance(questions_data, list):
                    suggested_questions.extend([q for q in questions_data if q and isinstance(q, str)])
                # Handle single string
                elif isinstance(questions_data, str) and questions_data.strip():
                    suggested_questions.append(questions_data)
            
            # Pattern 2: Check attachment_id or type for question indicators
            att_id = att.get('attachment_id', '')
            att_type = att.get('type', '')
            if 'question' in str(att_id).lower() or 'question' in str(att_type).lower():
                # Extract questions from the attachment content
                content = att.get('content') or att.get('text') or att.get('data')
                if isinstance(content, dict) and 'questions' in content:
                    questions_list = content.get('questions', [])
                    if isinstance(questions_list, list):
                        suggested_questions.extend([q for q in questions_list if q and isinstance(q, str)])
                elif isinstance(content, list):
                    suggested_questions.extend([q for q in content if q and isinstance(q, str)])
                elif isinstance(content, str) and content.strip():
                    suggested_questions.append(content)
        
        if suggested_questions:
            print(f"💡 Extracted {len(suggested_questions)} suggested questions")
            for i, q in enumerate(suggested_questions[:3]):  # Log first 3
                print(f"   Q{i+1}: {q[:80]}...")
        
        return suggested_questions

    def clear_conversation(self):
        """Clear the current conversation ID to start fresh."""
        self.current_conversation_id = None

    def get_current_conversation_id(self) -> str:
        """Get the current conversation ID."""
        return self.current_conversation_id
    
    def get_current_message_id(self) -> str:
        """Get the current message ID."""
        return self.current_message_id
    
    def send_message_feedback(self, conversation_id: str, message_id: str, rating: str) -> bool:
        """
        Send feedback for a specific message using the Databricks Genie API.
        
        Args:
            conversation_id: The conversation ID
            message_id: The message ID to provide feedback for
            rating: The rating - "POSITIVE", "NEGATIVE", or "NONE"
            
        Returns:
            bool: True if feedback was sent successfully, False otherwise
        """
        try:
            url = f"{self.base_url}/api/2.0/genie/spaces/{self.space_id}/conversations/{conversation_id}/messages/{message_id}/feedback"
            payload = {"rating": rating}
            
            print(f"📡 Sending feedback: {rating} for message {message_id}")
            resp = self._make_request("post", url, json=payload, timeout=30)
            resp.raise_for_status()
            
            print(f"✅ Feedback sent successfully")
            return True
            
        except Exception as e:
            print(f"❌ Error sending feedback: {e}")
            return False

