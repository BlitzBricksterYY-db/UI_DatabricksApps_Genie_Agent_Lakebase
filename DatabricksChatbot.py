import dash
from dash import html, dcc, Input, Output, State, no_update
import dash_bootstrap_components as dbc
import dash_ag_grid as dag
from genie_api_utils import GenieConversationClient
import pandas as pd
import urllib.parse
import plotly.express as px
import plotly.graph_objects as go
import json
import os
import time
import random
from databricks.vector_search.client import VectorSearchClient
import html as html_lib  # For html.unescape() - avoid conflict with dash.html


# ──────────────────────────────────────────────────────────────────────────────
# CONSTANTS & STYLES
# ──────────────────────────────────────────────────────────────────────────────
RIGHT_SIDEBAR_STYLE = {
    "position": "fixed", "top": 0, "right": 0, "bottom": 0,
    "width": "24rem", "padding": "2rem 1rem", "background-color": "#1a1a1a",
    "overflow-y": "auto", "transition": "right 0.3s ease-in-out", "zIndex": 1001,
    "border-left": "1px solid #333"
}
RIGHT_SIDEBAR_HIDDEN_STYLE = {**RIGHT_SIDEBAR_STYLE, "right": "-24rem"}

CENTER_CONTENT_STYLE = {
    "transition": "margin-right 0.3s ease-in-out",
    "margin-right": "2rem",
    "padding": "2rem 1rem",
    "height": "100vh",
    "display": "flex", "flexDirection": "column",
}
CENTER_CONTENT_STYLE_R_OPEN = {**CENTER_CONTENT_STYLE, "margin-right": "26rem"}

id_dict = {
    'CITI': ['35718813B8FC43B281D9E6B61F53AB63'],
    'Howmet': ['123test'],
    'Devoted Health': ['456test'],
    'FE Super SA': ['Rohan Parikh'],
    'FE Super SSA': ['Yang Yang']
}

# Sample questions pool for empty chat state
SAMPLE_QUESTIONS = [
    "What is the total claims count, earned rebate per claim, guarantee per claim, rebate credit per claim in 2024 and 2025?",
    "Show the drugs, sum of claims count, earned rebate per claim, guarantee per claim, rebate credit per claim that earned rebate credits in 2025.",
    "Show the top clients in 2025 with the highest rebate exposure?",
    "Show the top 10 new clients in 2025 with the highest rebate exposure?",
    "Show the top 10 old clients in 2025 with the highest rebate exposure? Show the rebate exposure for these clients in 2024 as well.",
    "Show the earned gpo, rebate guarantee, rebate credits and total rebate exposure by channel for the top 10 new clients in 2025",
    "Show the earned gpo, rebate guarantee, rebate credits and total rebate exposure by channel for the top 10 old clients in 2025",
    "Show the top 10 drugs with the highest and lowest rebate exposure in 2024 and 2025 for (pick one client- COMMERCIAL VEHICLE GROUP). Show the earned rebate per claim, guarantee per claim, rebate credit per claim as well.",
    "Show the total claims count, earned rebate per claim, guarantee per claim, rebate credit per claim by channel for the top 5 clients with the highest rebate exposure in 2025 and 2024",
    "Show the Dupixent claims share percentage in specialty channel for the top 10 clients with highest and lowest rebate exposure in 2025. Order the clients by the rebate exposure"
]

# ──────────────────────────────────────────────────────────────────────────────
# CHATBOT CLASS
# ──────────────────────────────────────────────────────────────────────────────
class DatabricksChatbot:
    def __init__(self, app):
        self.app = app

        # Genie client (use system OAuth as discussed previously)
        self.genie = GenieConversationClient()

        # Vector Search client — use the app’s SP OAuth creds injected by Apps
        self.vector_search_client = VectorSearchClient(
            workspace_url=os.environ["DATABRICKS_HOST"],
            service_principal_client_id=os.environ["DATABRICKS_CLIENT_ID"],
            service_principal_client_secret=os.environ["DATABRICKS_CLIENT_SECRET"],
        )

        # Index name (bind via App resources -> valueFrom in app.yaml)
        self.vector_search_index_name = os.getenv(
            "VECTOR_SEARCH_NAME", "yyang.csv_health.questions_table_vs"
        )

        self.last_autocomplete_time = 0
        self.autocomplete_debounce_delay = 0.3
        self.layout = self._create_layout()
        self._create_callbacks()
        self._inject_css()

    # ───────────────────────── VECTOR SEARCH METHODS ──────────────────────
    def _get_autocomplete_suggestions(self, query_text, num_results=5):
        """
        Get autocomplete suggestions from Databricks vector search index.
        Returns: (suggestions_list, error_message)
        """
        if not query_text or len(query_text.strip()) < 2:
            return [], None
        
        try:
            # Get the vector search index
            index = self.vector_search_client.get_index(
                index_name=self.vector_search_index_name
            )
            
            # Perform similarity search
            results = index.similarity_search(
                query_text=query_text,
                columns=["query"],
                num_results=num_results
            )
            
            # Extract suggestions from results
            suggestions = []
            if results and 'result' in results and 'data_array' in results['result']:
                for row in results['result']['data_array']:
                    if len(row) > 0:
                        # Assuming the first column contains the question/suggestion
                        suggestion = str(row[0]).strip()
                        if suggestion and suggestion not in suggestions:
                            suggestions.append(suggestion)
            
            return suggestions[:num_results], None
            
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Vector Search Error: {error_msg}")
            
            # Return user-friendly error message
            if "not found" in error_msg.lower() or "does not exist" in error_msg.lower():
                return [], f"⚠️ Vector Search index '{self.vector_search_index_name}' not found. Autocomplete is unavailable."
            elif "permission" in error_msg.lower() or "unauthorized" in error_msg.lower():
                return [], "⚠️ Permission denied accessing Vector Search. Check your credentials."
            elif "connection" in error_msg.lower() or "timeout" in error_msg.lower():
                return [], "⚠️ Cannot connect to Vector Search service. Check network connection."
            else:
                return [], f"⚠️ Vector Search unavailable: {error_msg[:100]}"

    # ───────────────────────── LAYOUT ────────────────────────────
    def _create_layout(self):
        # ── Header with title and logo ──────────────────────────────────
        header = html.Div(
            [
                html.Div(
                    [
                        html.H1(
                            "GenAI Data Assistant",
                            style={
                                "color": "#1976D2",
                                "fontSize": "2.5rem",
                                "fontWeight": "700",
                                "margin": "0",
                                "fontFamily": "'Inter', sans-serif",
                                "textShadow": "2px 2px 4px rgba(0,0,0,0.1)"
                            }
                        )
                    ],
                    style={
                        "display": "flex",
                        "alignItems": "center",
                        "padding": "2rem 0",
                        "borderBottom": "3px solid #1976D2",
                        "marginBottom": "2rem",
                        "background": "linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)",
                        "borderRadius": "15px",
                        "padding": "2rem",
                        "boxShadow": "0 4px 20px rgba(0,0,0,0.1)"
                    }
                )
            ],
            style={"marginBottom": "2rem"}
        )

        # ── Right sidebar (client filter) ───────────────────────────
        right_sidebar = html.Div(
            [
                html.Div(
                    [
                        html.H5(
                            "Client Filter",
                            style={
                                "color": "#1976D2",
                                "fontWeight": "600",
                                "marginBottom": "1rem",
                                "fontSize": "1.2rem"
                            }
                        ),
                        html.Hr(style={"borderColor": "#1976D2", "borderWidth": "2px"}),
                        dcc.Dropdown(
                            id="client-dropdown",
                            options=[
                                {"label": client_name, "value": f"client='{client_name}'"}
                                for client_name in id_dict.keys()
                            ],
                            placeholder="Select a client",
                            className="mb-3",
                            style={"borderRadius": "8px"},
                            clearable=True,
                        ),
                        dcc.Store(id="scenario-options-store"),
                        html.H5(
                            "Scenario Filter",
                            style={
                                "color": "#1976D2",
                                "fontWeight": "600",
                                "marginBottom": "1rem",
                                "fontSize": "1.2rem"
                            }
                        ),
                        html.Hr(style={"borderColor": "#1976D2", "borderWidth": "2px"}),
                        dcc.Dropdown(
                            id="scenario-dropdown",
                            options=[],
                            placeholder="Select a scenario",
                            style={"borderRadius": "8px"}
                        ),
                    ],
                    style={
                        "background": "linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%)",
                        "padding": "2rem",
                        "borderRadius": "15px",
                        "boxShadow": "0 4px 20px rgba(0,0,0,0.1)",
                        "border": "2px solid #e9ecef"
                    }
                )
            ],
            id="right-sidebar",
            style=RIGHT_SIDEBAR_HIDDEN_STYLE,
        )

        # ── Center (chat) content ─────────────────────────────────────
        chat_history_div = html.Div(
            id="chat-history",
            className="chat-history",
            style={"overflowY": "auto", "flexGrow": 1, "maxHeight": "calc(100vh - 350px)"},
        )
        
        chat_card = dbc.Card(
            html.Div(
                [chat_history_div],
                style={
                    "display": "flex",
                    "flexDirection": "column",
                    "height": "100%",
                    "minHeight": 0,
                },
            ),
            className="chat-card flex-grow-1",
            style={
                "borderRadius": "15px",
                "border": "none",
                "boxShadow": "0 8px 32px rgba(0,0,0,0.1)"
            }
        )

        center_content = html.Div(
            [
                html.Div(
                    dbc.Button(
                        html.I(className="fas fa-cog"),
                        id="toggle-right-sidebar-button",
                        n_clicks=0,
                        className="sidebar-toggle-button",
                        style={
                            "background": "#1976D2",
                            "border": "none",
                            "borderRadius": "50%",
                            "width": "50px",
                            "height": "50px",
                            "boxShadow": "0 4px 15px rgba(215,30,40,0.3)"
                        }
                    ),
                    style={
                        "position": "absolute",
                        "top": "1.5rem",
                        "right": "1rem",
                        "zIndex": 1002,
                    },
                ),
                header,
                chat_card,
                
                # Input area container - sticky at bottom
                html.Div(
                    [
                        # Autocomplete suggestions container
                        html.Div(
                            id="autocomplete-container",
                            children=[],
                            style={
                                "position": "relative",
                                "marginBottom": "0.5rem",
                                "display": "none",
                                "zIndex": 2000,
                            }
                        ),
                        
                        dbc.InputGroup(
                            [
                                dbc.Input(
                                    id="user-input",
                                    placeholder="Type your message here... Press Tab for autocomplete",
                                    type="text",
                                    style={
                                        "borderRadius": "25px 0 0 25px",
                                        "border": "2px solid #e9ecef",
                                        "padding": "12px 20px",
                                        "fontSize": "1rem"
                                    },
                                    debounce=True
                                ),
                                dbc.Button(
                                    html.I(className="fas fa-paper-plane"),
                                    id="send-button",
                                    color="primary",
                                    n_clicks=0,
                                    className="ms-2",
                                    title="Send",
                                    style={
                                        "borderRadius": "0 25px 25px 0",
                                        "background": "#1976D2",
                                        "border": "none",
                                        "padding": "12px 20px",
                                        "fontWeight": "600",
                                        "fontSize": "1.1rem"
                                    }
                                ),
                                dbc.Button(
                                    html.I(className="fas fa-file-pen"),
                                    id="clear-button",
                                    color="danger",
                                    n_clicks=0,
                                    className="ms-2",
                                    title="New Chat",
                                    style={
                                        "borderRadius": "25px",
                                        "background": "#6c757d",
                                        "border": "none",
                                        "padding": "12px 20px",
                                        "fontWeight": "600",
                                        "fontSize": "1.1rem"
                                    }
                                ),
                                dbc.Button(
                                    "📊",
                                    id="create-graph-button",
                                    color="success",
                                    n_clicks=0,
                                    className="ms-2",
                                    title="Create Graph",
                                    style={
                                        "borderRadius": "25px",
                                        "background": "#28a745",
                                        "border": "none",
                                        "padding": "12px 20px",
                                        "fontWeight": "600",
                                        "fontSize": "1.1rem"
                                    }
                                ),
                            ],
                            className="mt-3",
                        ),
                    ],
                    style={
                        "flexShrink": 0,
                        "padding": "1rem 0",
                        "borderTop": "1px solid #e9ecef",
                        "backgroundColor": "rgba(255,255,255,0.95)",
                        "backdropFilter": "blur(10px)",
                        "zIndex": 100
                    }
                ),
                
                # Graph Creation Modal
                dbc.Modal(
                    [
                        dbc.ModalHeader(
                            dbc.ModalTitle("Create Graph from Data"),
                            close_button=True
                        ),
                        dbc.ModalBody([
                            html.Div([
                                html.H6("Select Graph Type:", className="mb-3"),
                                dcc.Dropdown(
                                    id="graph-type-dropdown",
                                    options=[
                                        {"label": "Line Chart", "value": "line"},
                                        {"label": "Bar Chart", "value": "bar"},
                                        {"label": "Scatter Plot", "value": "scatter"},
                                        {"label": "Area Chart", "value": "area"},
                                        {"label": "Pie Chart", "value": "pie"},
                                        {"label": "Histogram", "value": "histogram"}
                                    ],
                                    value="line",
                                    placeholder="Choose graph type",
                                    style={"marginBottom": "1rem"}
                                ),
                                html.H6("Select X-Axis Column:", className="mb-3"),
                                dcc.Dropdown(
                                    id="x-axis-dropdown",
                                    options=[],
                                    placeholder="Choose X-axis column",
                                    style={"marginBottom": "1rem"}
                                ),
                                html.H6("Select Y-Axis Column:", className="mb-3"),
                                dcc.Dropdown(
                                    id="y-axis-dropdown",
                                    options=[],
                                    placeholder="Choose Y-axis column",
                                    style={"marginBottom": "1rem"}
                                ),
                                html.Div(id="graph-preview-container", style={"marginTop": "1rem"})
                            ])
                        ]),
                        dbc.ModalFooter([
                            dbc.Button("Cancel", id="cancel-graph-button", className="ms-auto"),
                            dbc.Button("Create Graph", id="confirm-graph-button", color="primary")
                        ])
                    ],
                    id="graph-modal",
                    size="lg",
                    is_open=False,
                    backdrop="static"
                ),
                dcc.Store(id="right-sidebar-is-open", data=False),
                dcc.Store(id="assistant-trigger"),
                dcc.Store(id="chat-history-store"),
                dcc.Store(id="conversation-id-store"),
                dcc.Store(id="current-data-store"),
                dcc.Store(id="feedback-state-store", data={}),
            ],
            id="page-content",
            style=CENTER_CONTENT_STYLE,
        )

        return html.Div(
            [dcc.Location(id="url", refresh=False), right_sidebar, center_content]
        )

    # ───────────────────────── CALLBACKS ──────────────────────────
    def _create_callbacks(self):
        # toggle sidebar
        @self.app.callback(
            [Output('right-sidebar', 'style'), Output('page-content', 'style'), Output('right-sidebar-is-open', 'data')],
            Input('toggle-right-sidebar-button', 'n_clicks'),
            State('right-sidebar-is-open', 'data'),
            prevent_initial_call=True,
        )
        def _toggle(_, is_open):
            open_ = not is_open
            return (
                RIGHT_SIDEBAR_STYLE if open_ else RIGHT_SIDEBAR_HIDDEN_STYLE,
                CENTER_CONTENT_STYLE_R_OPEN if open_ else CENTER_CONTENT_STYLE,
                open_,
            )

        @self.app.callback(
            Output('scenario-dropdown', 'options'),
            Output('scenario-dropdown', 'style'),
            Input('client-dropdown', 'value'),
        )
        def update_scenario_dropdown(client):
            if not client:
                return [], {"display": "none"}
            client_key = client.split('=')[1].strip("'")
            options = [{"label": id, "value": "scenario_id='" + id + "'"} for id in id_dict.get(client_key, [])]
            return options, {"display": "block"}

        # Initialize chat history on page load
        @self.app.callback(
            Output('chat-history', 'children'),
            Input('chat-history-store', 'data'),
            prevent_initial_call=False,
        )
        def _initialize_chat(history):
            """Initialize chat display with empty state (sample questions) on first load"""
            if history is None or len(history) == 0:
                return self._render_history([])
            return dash.no_update

        # send user message
        @self.app.callback(
            Output('assistant-trigger', 'data'),
            Output('chat-history-store', 'data', allow_duplicate=True),
            Output('chat-history', 'children', allow_duplicate=True),
            Output('user-input', 'value'),
            Input('send-button', 'n_clicks'), Input('user-input', 'n_submit'),
            State('user-input', 'value'), State('chat-history-store', 'data'),
            State('client-dropdown', 'value'), State('scenario-dropdown', 'value'),
            State('conversation-id-store', 'data'),
            prevent_initial_call=True,
        )
        def _send(_, __, txt, history, client, scenario, conversation_id):
            if not txt or not txt.strip():
                return dash.no_update
            history = history or []
            history.append({'role': 'user', 'content': txt})
            display = self._render_history(history) + [self._typing_indicator()]
            combined_filter = " AND ".join(filter(None, [client, scenario]))
            return {'trigger': True, 'filter': combined_filter, 'conversation_id': conversation_id}, history, display, ''

        # receive assistant message
        @self.app.callback(
            Output('chat-history-store', 'data', allow_duplicate=True),
            Output('chat-history', 'children', allow_duplicate=True),
            Output('conversation-id-store', 'data', allow_duplicate=True),
            Input('assistant-trigger', 'data'), State('chat-history-store', 'data'),
            prevent_initial_call=True,
        )
        def _receive(trigger, history):
            if not trigger or not trigger.get('trigger'):
                return dash.no_update
            history = history or []
            last = history[-1]['content']
            prompt = (f"For {trigger.get('filter')}: " if trigger.get('filter') else '') + last
            
            # Use existing conversation ID if available, otherwise start new conversation
            conversation_id = trigger.get('conversation_id')

            reply, message_id = self.genie.ask(prompt, conversation_id=conversation_id)
            
            # Get the current conversation ID (either existing or newly created)
            current_conv_id = self.genie.get_current_conversation_id()
            print(f"🆔 New conversation ID: {current_conv_id}")
            print(f"🆔 New message ID: {message_id}")
            
            history.append({
                'role': 'assistant', 
                'content': reply,
                'message_id': message_id,
                'conversation_id': current_conv_id
            })
            return history, self._render_history(history), current_conv_id

        # clear chat
        @self.app.callback(
            Output('chat-history-store', 'data', allow_duplicate=True),
            Output('chat-history', 'children', allow_duplicate=True),
            Output('conversation-id-store', 'data', allow_duplicate=True),
            Output('current-data-store', 'data', allow_duplicate=True),
            Output('user-input', 'value', allow_duplicate=True),
            Input('clear-button', 'n_clicks'),
            prevent_initial_call=True,
        )
        def _clear(n):
            if n:
                print("🧹 Clearing chat and resetting conversation")
                # Clear the conversation in the Genie client
                self.genie.clear_conversation()
                # Return empty history and render the empty state with sample questions
                return [], self._render_history([]), None, None, ""
            raise dash.exceptions.PreventUpdate

        # Graph creation callbacks
        @self.app.callback(
            Output('graph-modal', 'is_open'),
            Output('x-axis-dropdown', 'options'),
            Output('y-axis-dropdown', 'options'),
            Input('create-graph-button', 'n_clicks'),
            Input('cancel-graph-button', 'n_clicks'),
            Input('confirm-graph-button', 'n_clicks'),
            State('current-data-store', 'data'),
            prevent_initial_call=True,
        )
        def toggle_graph_modal(create_clicks, cancel_clicks, confirm_clicks, current_data):
            ctx = dash.callback_context
            if not ctx.triggered:
                return False, [], []
            
            button_id = ctx.triggered[0]['prop_id'].split('.')[0]
            
            if button_id == 'create-graph-button' and current_data:
                # Generate column options for dropdowns
                # Generate column options for dropdowns
                columns = current_data.get('columns', [])
                column_options = [{"label": col, "value": col} for col in columns]
                return True, column_options, column_options
            elif button_id in ['cancel-graph-button', 'confirm-graph-button']:
                return False, [], []
            
            return False, [], []

        @self.app.callback(
            Output('graph-preview-container', 'children'),
            Input('graph-type-dropdown', 'value'),
            Input('x-axis-dropdown', 'value'),
            Input('y-axis-dropdown', 'value'),
            State('current-data-store', 'data'),
            prevent_initial_call=True,
        )
        def update_graph_preview(graph_type, x_col, y_col, current_data):
            if not all([graph_type, x_col, y_col, current_data]):
                return html.Div("Please select all options to see preview")
            
            try:
                df = pd.DataFrame(current_data['data'])
                
                # Try to convert Y-axis column to numeric if it's not already (handles string numbers from JSON)
                if graph_type != 'pie' and y_col in df.columns:
                    try:
                        df[y_col] = pd.to_numeric(df[y_col], errors='ignore')
                    except Exception:
                        pass  # Keep original dtype if conversion fails
                
                if graph_type == 'line':
                    fig = px.line(df, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
                elif graph_type == 'bar':
                    fig = px.bar(df, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
                elif graph_type == 'scatter':
                    fig = px.scatter(df, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
                elif graph_type == 'area':
                    fig = px.area(df, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
                elif graph_type == 'pie':
                    fig = px.pie(df, values=y_col, names=x_col, title=f"Distribution of {y_col}")
                elif graph_type == 'histogram':
                    fig = px.histogram(df, x=x_col, title=f"Distribution of {x_col}")
                else:
                    return html.Div("Invalid graph type selected")
                
                # Fix Y-axis reversal issue - ensure Y-axis is not reversed
                if graph_type != 'pie':  # Pie charts don't have a Y-axis
                    # Explicitly reset Y-axis to ensure it's not reversed
                    # Calculate proper range if Y values are numeric
                    if pd.api.types.is_numeric_dtype(df[y_col]):
                        y_min = float(df[y_col].min())
                        y_max = float(df[y_col].max())
                        # Add small padding (5% on each side)
                        padding = (y_max - y_min) * 0.05 if y_max != y_min else abs(y_max) * 0.05 if y_max != 0 else 1
                        y_range = [y_min - padding, y_max + padding]
                        fig.update_yaxes(range=y_range, autorange=False)
                    else:
                        fig.update_yaxes(autorange=True)
                
                fig.update_layout(
                    template="plotly_white",
                    height=400,
                    margin=dict(l=50, r=50, t=80, b=50)
                )
                
                return dcc.Graph(figure=fig, config={'displayModeBar': True})
                
            except Exception as e:
                return html.Div(f"Error creating preview: {str(e)}", style={"color": "red"})

        @self.app.callback(
            Output('chat-history-store', 'data', allow_duplicate=True),
            Output('chat-history', 'children', allow_duplicate=True),
            Input('confirm-graph-button', 'n_clicks'),
            State('graph-type-dropdown', 'value'),
            State('x-axis-dropdown', 'value'),
            State('y-axis-dropdown', 'value'),
            State('current-data-store', 'data'),
            State('chat-history-store', 'data'),
            prevent_initial_call=True,
        )
        def create_final_graph(n_clicks, graph_type, x_col, y_col, current_data, chat_history):
            if not all([graph_type, x_col, y_col, current_data]):
                return no_update, no_update
            
            try:
                df = pd.DataFrame(current_data['data'])
                
                # Try to convert Y-axis column to numeric if it's not already (handles string numbers from JSON)
                if graph_type != 'pie' and y_col in df.columns:
                    try:
                        df[y_col] = pd.to_numeric(df[y_col], errors='ignore')
                    except Exception:
                        pass  # Keep original dtype if conversion fails
                
                if graph_type == 'line':
                    fig = px.line(df, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
                elif graph_type == 'bar':
                    fig = px.bar(df, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
                elif graph_type == 'scatter':
                    fig = px.scatter(df, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
                elif graph_type == 'area':
                    fig = px.area(df, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
                elif graph_type == 'pie':
                    fig = px.pie(df, values=y_col, names=x_col, title=f"Distribution of {y_col}")
                elif graph_type == 'histogram':
                    fig = px.histogram(df, x=x_col, title=f"Distribution of {x_col}")
                else:
                    return no_update, no_update
                
                # Fix Y-axis reversal issue - ensure Y-axis is not reversed
                if graph_type != 'pie':  # Pie charts don't have a Y-axis
                    # Explicitly reset Y-axis to ensure it's not reversed
                    # Calculate proper range if Y values are numeric
                    if pd.api.types.is_numeric_dtype(df[y_col]):
                        y_min = float(df[y_col].min())
                        y_max = float(df[y_col].max())
                        # Add small padding (5% on each side)
                        padding = (y_max - y_min) * 0.05 if y_max != y_min else abs(y_max) * 0.05 if y_max != 0 else 1
                        y_range = [y_min - padding, y_max + padding]
                        fig.update_yaxes(range=y_range, autorange=False)
                    else:
                        fig.update_yaxes(autorange=True)
                
                fig.update_layout(
                    template="plotly_white",
                    height=500,
                    margin=dict(l=50, r=50, t=80, b=50),
                    title_x=0.5,
                    title_font_size=18
                )
                
                # Create graph message to add to chat history
                graph_message = {
                    'role': 'assistant',
                    'content': f'__GRAPH___{graph_type}__{x_col}__{y_col}__',
                    'graph_data': {
                        'figure': fig,
                        'graph_type': graph_type,
                        'x_col': x_col,
                        'y_col': y_col,
                        'timestamp': pd.Timestamp.now().isoformat()
                    }
                }
                
                # Add graph message to chat history
                chat_history = chat_history or []
                chat_history.append(graph_message)
                
                # Re-render the chat history with the new graph
                return chat_history, self._render_history(chat_history)
                
            except Exception as e:
                error_msg = f"Error creating graph: {str(e)}"
                error_message = {
                    'role': 'assistant',
                    'content': error_msg
                }
                chat_history = chat_history or []
                chat_history.append(error_message)
                return chat_history, self._render_history(chat_history)

        @self.app.callback(
            Output('current-data-store', 'data', allow_duplicate=True),
            Input('chat-history-store', 'data'),
            prevent_initial_call=True,
        )
        def update_current_data(chat_history):
            if not chat_history:
                return None
            
            # Look for the most recent assistant message with table data
            for msg in reversed(chat_history):
                if msg['role'] == 'assistant' and '__INTERACTIVE_TABLE__' in msg['content']:
                    try:
                        # Extract table data
                        start_marker = "__INTERACTIVE_TABLE__"
                        end_marker = "__END_TABLE__"
                        start_idx = msg['content'].find(start_marker) + len(start_marker)
                        end_idx = msg['content'].find(end_marker)
                        
                        if start_idx < end_idx:
                            table_json = msg['content'][start_idx:end_idx]
                            df = pd.DataFrame(json.loads(table_json))
                            
                            return {
                                'data': df.to_dict('records'),
                                'columns': df.columns.tolist(),
                                'timestamp': pd.Timestamp.now().isoformat()
                            }
                    except Exception as e:
                        print(f"Error parsing table data: {e}")
                        continue
            
            return None



        # Enable/disable Create Graph button based on data availability
        @self.app.callback(
            Output('create-graph-button', 'disabled'),
            Output('create-graph-button', 'style'),
            Input('current-data-store', 'data'),
            prevent_initial_call=True,
        )
        def toggle_create_graph_button(current_data):
            if current_data and current_data.get('data'):
                # Enable button and show success styling
                return False, {
                    "borderRadius": "25px",
                    "background": "#28a745",
                    "border": "none",
                    "padding": "12px 25px",
                    "fontWeight": "600",
                    "opacity": "1"
                }
            else:
                # Disable button and show muted styling
                return True, {
                    "borderRadius": "25px",
                    "background": "#6c757d",
                    "border": "none",
                    "padding": "12px 25px",
                    "fontWeight": "600",
                    "opacity": "0.6"
                }

        # ───────────────────────── AUTOCOMPLETE CALLBACKS ──────────────────────
        @self.app.callback(
            [Output('autocomplete-container', 'children'),
             Output('autocomplete-container', 'style')],
            Input('user-input', 'value'),
            prevent_initial_call=True,
        )
        def update_autocomplete_suggestions(input_value):
            if not input_value or len(input_value.strip()) < 2:
                return [], {"display": "none"}
            
            suggestions, error_message = self._get_autocomplete_suggestions(input_value)
            
            # If there's an error, show error message
            if error_message:
                error_style = {
                    "position": "relative",
                    "marginBottom": "0.5rem",
                    "display": "block",
                    "background": "#fff3cd",
                    "border": "1px solid #ffc107",
                    "borderRadius": "10px",
                    "padding": "10px",
                    "boxShadow": "0 4px 15px rgba(0,0,0,0.1)"
                }
                
                return [
                    html.Div([
                        html.I(className="fas fa-exclamation-triangle", style={"marginRight": "8px", "color": "#856404"}),
                        html.Span(error_message, style={"color": "#856404", "fontSize": "0.9rem"})
                    ])
                ], error_style
            
            if not suggestions:
                return [], {"display": "none"}
            
            # Create suggestion buttons
            suggestion_buttons = []
            for i, suggestion in enumerate(suggestions):
                suggestion_buttons.append(
                    dbc.Button(
                        suggestion,
                        id={"type": "autocomplete-suggestion", "index": i},
                        color="light",
                        outline=True,
                        size="sm",
                        className="mb-1 me-1",
                        style={
                            "textAlign": "left",
                            "whiteSpace": "normal",
                            "wordWrap": "break-word",
                            "maxWidth": "100%",
                            "border": "1px solid #1976D2",
                            "color": "#1976D2"
                        }
                    )
                )
            
            container_style = {
                "position": "relative",
                "marginBottom": "0.5rem",
                "display": "block",
                "background": "white",
                "border": "1px solid #e9ecef",
                "borderRadius": "10px",
                "padding": "10px",
                "boxShadow": "0 4px 15px rgba(0,0,0,0.1)",
                "maxHeight": "200px",
                "overflowY": "auto"
            }
            
            return [
                html.Div([
                    html.H6("Suggestions:", style={"marginBottom": "0.5rem", "color": "#1976D2"}),
                    html.Div(suggestion_buttons)
                ])
            ], container_style

        @self.app.callback(
            [Output('user-input', 'value', allow_duplicate=True),
             Output('autocomplete-container', 'children', allow_duplicate=True),
             Output('autocomplete-container', 'style', allow_duplicate=True)],
            Input({"type": "autocomplete-suggestion", "index": dash.dependencies.ALL}, "n_clicks"),
            State({"type": "autocomplete-suggestion", "index": dash.dependencies.ALL}, "children"),
            prevent_initial_call=True,
        )
        def select_autocomplete_suggestion(n_clicks_list, suggestion_texts):
            if not any(n_clicks_list):
                return dash.no_update, dash.no_update, dash.no_update
            
            # Find which button was clicked
            ctx = dash.callback_context
            if not ctx.triggered:
                return dash.no_update, dash.no_update, dash.no_update
            
            button_id = ctx.triggered[0]['prop_id'].split('.')[0]
            button_index = json.loads(button_id)['index']
            
            selected_suggestion = suggestion_texts[button_index]
            
            # Hide autocomplete and set input value
            return selected_suggestion, [], {"display": "none"}

        # ───────────────────────── SUGGESTED QUESTIONS CALLBACK ──────────────────────────
        @self.app.callback(
            Output('assistant-trigger', 'data', allow_duplicate=True),
            Output('chat-history-store', 'data', allow_duplicate=True),
            Output('chat-history', 'children', allow_duplicate=True),
            Input({"type": "suggested-question-btn", "index": dash.dependencies.ALL}, "n_clicks"),
            State({"type": "suggested-question-btn", "index": dash.dependencies.ALL}, "children"),
            State('chat-history-store', 'data'),
            State('client-dropdown', 'value'),
            State('scenario-dropdown', 'value'),
            State('conversation-id-store', 'data'),
            prevent_initial_call=True,
        )
        def handle_suggested_question_click(n_clicks_list, button_children_list, history, client, scenario, conversation_id):
            ctx = dash.callback_context
            if not ctx.triggered or not any(n_clicks_list):
                return dash.no_update, dash.no_update, dash.no_update
            
            # Get the button that was clicked
            button_id = json.loads(ctx.triggered[0]['prop_id'].split('.')[0])
            button_index = button_id['index']
            
            # Find the question text from button children
            # button_children_list is a list of button contents, find the one that matches
            clicked_button_idx = None
            for idx, n_clicks in enumerate(n_clicks_list):
                if n_clicks and n_clicks > 0:
                    clicked_button_idx = idx
                    break
            
            if clicked_button_idx is None:
                return dash.no_update, dash.no_update, dash.no_update
            
            # Extract question text from button children (button_children is a list with icon and text)
            button_content = button_children_list[clicked_button_idx]
            # The button children is a list like [icon_component, "question text"]
            # We need to extract just the text
            if isinstance(button_content, list):
                question = button_content[-1] if len(button_content) > 0 else ""
            else:
                question = str(button_content)
            
            print(f"💡 Suggested question clicked: {question}")
            
            # Add user message to history
            history = history or []
            history.append({'role': 'user', 'content': question})
            
            # Render with typing indicator
            display = self._render_history(history) + [self._typing_indicator()]
            
            # Trigger assistant response
            combined_filter = " AND ".join(filter(None, [client, scenario]))
            
            return (
                {'trigger': True, 'filter': combined_filter, 'conversation_id': conversation_id},
                history,
                display
            )

        # ───────────────────────── FEEDBACK CALLBACKS ──────────────────────────
        # Feedback button clicks
        @self.app.callback(
            Output('feedback-state-store', 'data', allow_duplicate=True),
            Input({"type": "feedback-btn", "rating": dash.dependencies.ALL, "msg_id": dash.dependencies.ALL, "conv_id": dash.dependencies.ALL}, "n_clicks"),
            State('feedback-state-store', 'data'),
            prevent_initial_call=True,
        )
        def handle_feedback_clicks(n_clicks_list, feedback_state):
            ctx = dash.callback_context
            if not ctx.triggered or not any(n_clicks_list):
                return dash.no_update
            
            # Get the button that was clicked
            button_id = json.loads(ctx.triggered[0]['prop_id'].split('.')[0])
            rating = button_id['rating']
            msg_id = button_id['msg_id']
            conv_id = button_id['conv_id']
            
            feedback_state = feedback_state or {}
            
            # Check if this message already has this rating
            current_rating = feedback_state.get(msg_id, {}).get('rating')
            
            if current_rating == rating:
                # Toggle off - remove rating (no active rating)
                new_rating = "NONE"
                # Remove from feedback state to indicate no active rating
                if msg_id in feedback_state:
                    del feedback_state[msg_id]
            else:
                # Set new rating
                new_rating = rating
                # Update feedback state
                feedback_state[msg_id] = {
                    'rating': new_rating,
                    'conversation_id': conv_id
                }
            
            # Send feedback to API
            success = self.genie.send_message_feedback(conv_id, msg_id, new_rating)
            
            return feedback_state

        # Review modal toggle
        @self.app.callback(
            Output({"type": "review-collapse", "msg_id": dash.dependencies.MATCH}, "is_open"),
            Input({"type": "feedback-btn", "rating": "NONE", "msg_id": dash.dependencies.MATCH, "conv_id": dash.dependencies.ALL}, "n_clicks"),
            Input({"type": "review-cancel", "msg_id": dash.dependencies.MATCH}, "n_clicks"),
            Input({"type": "review-send", "msg_id": dash.dependencies.MATCH}, "n_clicks"),
            State({"type": "review-collapse", "msg_id": dash.dependencies.MATCH}, "is_open"),
            prevent_initial_call=True,
        )
        def toggle_review_modal(review_clicks, cancel_clicks, send_clicks, is_open):
            ctx = dash.callback_context
            if not ctx.triggered:
                return dash.no_update
            
            button_id = ctx.triggered[0]['prop_id'].split('.')[0]
            
            if 'feedback-btn' in button_id:
                # Open modal when review button is clicked
                return True
            elif 'review-cancel' in button_id or 'review-send' in button_id:
                # Close modal when cancel or send is clicked
                return False
            
            return dash.no_update

        # Negative comment modal toggle
        @self.app.callback(
            Output({"type": "negative-collapse", "msg_id": dash.dependencies.MATCH}, "is_open"),
            Input({"type": "feedback-btn", "rating": "NEGATIVE", "msg_id": dash.dependencies.MATCH, "conv_id": dash.dependencies.ALL}, "n_clicks"),
            Input({"type": "negative-cancel", "msg_id": dash.dependencies.MATCH}, "n_clicks"),
            Input({"type": "negative-send", "msg_id": dash.dependencies.MATCH}, "n_clicks"),
            State({"type": "negative-collapse", "msg_id": dash.dependencies.MATCH}, "is_open"),
            prevent_initial_call=True,
        )
        def toggle_negative_modal(negative_clicks, cancel_clicks, send_clicks, is_open):
            ctx = dash.callback_context
            if not ctx.triggered:
                return dash.no_update
            
            button_id = ctx.triggered[0]['prop_id'].split('.')[0]
            
            if 'feedback-btn' in button_id:
                # Open modal when negative button is clicked
                return True
            elif 'negative-cancel' in button_id or 'negative-send' in button_id:
                # Close modal when cancel or send is clicked
                return False
            
            return dash.no_update

        # Update button styles based on feedback state
        @self.app.callback(
            [Output({"type": "feedback-btn", "rating": dash.dependencies.ALL, "msg_id": dash.dependencies.ALL, "conv_id": dash.dependencies.ALL}, "color"),
             Output({"type": "feedback-btn", "rating": dash.dependencies.ALL, "msg_id": dash.dependencies.ALL, "conv_id": dash.dependencies.ALL}, "outline")],
            [Input('feedback-state-store', 'data'), Input('chat-history', 'children')],
            State({"type": "feedback-btn", "rating": dash.dependencies.ALL, "msg_id": dash.dependencies.ALL, "conv_id": dash.dependencies.ALL}, "id"),
            prevent_initial_call=False,
        )
        def update_button_styles(feedback_state, chat_children, button_ids):
            if not button_ids:
                return [], []
            
            colors = []
            outlines = []
            
            for button_id in button_ids:
                if not button_id:
                    colors.append("light")
                    outlines.append(True)
                    continue
                
                msg_id = button_id['msg_id']
                rating = button_id['rating']
                
                # Get current rating for this message (None if no rating set)
                current_rating = None
                if feedback_state and msg_id in feedback_state:
                    current_rating = feedback_state[msg_id].get('rating')
                
                if current_rating == rating:
                    # Highlight the active button (Feature 09: Keep colors persistent)
                    if rating == 'POSITIVE':
                        colors.append("success")
                        outlines.append(False)
                    elif rating == 'NEGATIVE':
                        colors.append("danger")
                        outlines.append(False)
                    elif rating == 'NONE':  # Request review is active
                        colors.append("warning")
                        outlines.append(False)
                    else:
                        colors.append("light")
                        outlines.append(True)
                else:
                    # Default style for inactive buttons
                    colors.append("light")
                    outlines.append(True)
            
            return colors, outlines

        # Show SQL toggle callback
        @self.app.callback(
            Output({"type": "show-sql-collapse", "index": dash.dependencies.MATCH}, "is_open"),
            Input({"type": "show-sql-toggle", "index": dash.dependencies.MATCH}, "n_clicks"),
            State({"type": "show-sql-collapse", "index": dash.dependencies.MATCH}, "is_open"),
            prevent_initial_call=True,
        )
        def toggle_show_sql(n_clicks, is_open):
            if n_clicks:
                return not is_open
            return dash.no_update

    # ───────────────────────── RENDERING ──────────────────────────
    def _render_history(self, history):
        """
        Render chat history.
        • If history is empty, show 5 random sample questions
        • If a special interactive table marker is present, convert it to Dash DataTable
        and add a Download‑CSV button.
        • Otherwise render the text as a chat bubble.
        """
        rendered = []
        
        # Check if history is empty and show sample questions
        if not history or len(history) == 0:
            # Randomly sample 5 questions from the pool
            sample_questions = random.sample(SAMPLE_QUESTIONS, min(5, len(SAMPLE_QUESTIONS)))
            
            # Create welcome message
            welcome_section = html.Div([
                html.Div([
                    html.I(className="fas fa-sparkles", style={"fontSize": "3rem", "color": "#1976D2", "marginBottom": "1rem"}),
                    html.H3(
                        "Welcome to GenAI Rebate Assistant",
                        style={"color": "#2c3e50", "fontWeight": "600", "marginBottom": "1rem"}
                    ),
                    html.P(
                        "Ask me anything about rebates, claims, clients, and more. Here are some example questions to get you started:",
                        style={"color": "#6c757d", "fontSize": "1.1rem", "marginBottom": "2rem"}
                    ),
                ], style={"textAlign": "center", "padding": "2rem 1rem"}),
                
                # Sample question buttons
                html.Div([
                    html.H5(
                        [html.I(className="fas fa-lightbulb me-2"), "Try asking:"],
                        style={"color": "#1976D2", "fontWeight": "600", "marginBottom": "1rem"}
                    ),
                    html.Div([
                        dbc.Button(
                            [html.I(className="fas fa-comment-dots me-2"), question],
                            id={"type": "suggested-question-btn", "index": f"sample_{i}"},
                            color="info",
                            outline=True,
                            size="lg",
                            className="mb-3",
                            style={
                                "borderRadius": "15px",
                                "border": "2px solid #1976D2",
                                "color": "#1976D2",
                                "fontWeight": "500",
                                "fontSize": "16px",
                                "backgroundColor": "#f5f5f5",
                                "transition": "all 0.3s ease",
                                "width": "100%",
                                "textAlign": "left",
                                "padding": "1rem 1.5rem",
                                "whiteSpace": "normal",
                                "wordWrap": "break-word",
                                "lineHeight": "1.5"
                            }
                        ) for i, question in enumerate(sample_questions)
                    ])
                ], style={
                    "background": "linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%)",
                    "padding": "2rem",
                    "borderRadius": "15px",
                    "boxShadow": "0 4px 20px rgba(0,0,0,0.08)",
                    "maxWidth": "900px",
                    "margin": "0 auto"
                })
            ], style={
                "display": "flex",
                "flexDirection": "column",
                "justifyContent": "center",
                "alignItems": "center",
                "minHeight": "400px",
                "padding": "2rem"
            })
            
            return [welcome_section]

        for msg_idx, msg in enumerate(history):
            text = msg["content"]

            # ── detect graph marker ─────────
            if text.startswith("__GRAPH__") and "__" in text[8:]:
                try:
                    # Extract graph information
                    parts = text.split("__")
                    if len(parts) >= 4:
                        graph_type = parts[1]
                        x_col = parts[2]
                        y_col = parts[3]
                        
                        # Get graph data from the message
                        graph_data = msg.get('graph_data', {})
                        if graph_data and 'figure' in graph_data:
                            fig = graph_data['figure']
                            
                            # Create graph container
                            graph_content = [
                                # html.H4(f"Graph: {y_col} vs {x_col}", 
                                #        style={"color": "#1976D2", "textAlign": "center", "marginBottom": "1rem"}),
                                dcc.Graph(figure=fig, config={'displayModeBar': True})
                            ]
                            
                            # Add feedback buttons for assistant messages with message_id
                            if msg.get("message_id") and msg.get("conversation_id"):
                                feedback_buttons = self._create_feedback_buttons(msg["message_id"], msg["conversation_id"])
                                graph_content.append(feedback_buttons)
                            
                            rendered.append(
                                html.Div(
                                    graph_content,
                                    className="assistant-container mb-2",
                                    style={"marginTop": "2rem"}
                                )
                            )
                            continue
                except Exception as e:
                    print(f"Error rendering graph: {e}")
                    # Fallback to regular text if parsing fails
                    pass

            # ── detect interactive table marker ─────────
            if "__INTERACTIVE_TABLE__" in text and "__END_TABLE__" in text:
                # Extract the table data
                start_marker = "__INTERACTIVE_TABLE__"
                end_marker = "__END_TABLE__"
                start_idx = text.find(start_marker) + len(start_marker)
                end_idx = text.find(end_marker)
                
                if start_idx < end_idx:
                    table_json = text[start_idx:end_idx]
                    try:
                        df = pd.DataFrame(json.loads(table_json))
                        
                        # Dash DataTable with enhanced column width control and text handling
                        # Features:
                        # - Automatic column width sizing based on content type and length
                        # - Manual width constraints (min_width, max_width)
                        # - Text wrapping for long content
                        # - Tooltips for overflow content
                        # - Custom CSS classes for additional styling
                        # - Responsive design with horizontal scrolling
                        # - Column resizing support
                        
                        # Detect numeric columns for right-alignment
                        numeric_columns = []
                        for col in df.columns:
                            
                                # Only consider columns that are actually numeric in dtype, not just in content
                            if pd.api.types.is_numeric_dtype(df[col]):
                                numeric_columns.append(col)

                        
                        # Create AG Grid column definitions
                        columnDefs = []
                        for col in df.columns:
                            col_def = {
                                "field": col,
                                "headerName": col,
                                "sortable": True,
                                "filter": True,
                                "resizable": True,
                            }
                            
                            # Configure numeric columns
                            if col in numeric_columns:
                                col_def["type"] = "numericColumn"
                                
                                # Add number formatting (if not ID/year columns)
                                if not any(keyword in col.lower() for keyword in ["_yr", "year", "_cd", "gpi", "ndc", "_id"]):
                                    # Check first non-null value to determine decimal format
                                    first_val = df[col].dropna().iloc[0] if len(df[col].dropna()) > 0 else None
                                    if first_val is not None:
                                        if first_val == int(first_val):
                                            # No decimals - use integer format with commas
                                            col_def["valueFormatter"] = {"function": "d3.format(',d')(params.value)"}
                                        else:
                                            # Has decimals - use float format with commas, up to 2 decimal places
                                            col_def["valueFormatter"] = {"function": "d3.format(',.2f')(params.value)"}
                            
                            columnDefs.append(col_def)
                        
                        # Calculate adaptive height based on number of rows
                        num_rows = len(df)
                        # Header height (~50px) + row height (~42px each) + pagination (~50px if enabled)
                        # Add some padding for borders
                        header_height = 50
                        row_height = 42
                        pagination_height = 50 if num_rows > 10 else 0  # Only show pagination if > 10 rows
                        border_padding = 4
                        
                        # Calculate adaptive height (min 150px, max 600px)
                        calculated_height = header_height + (num_rows * row_height) + pagination_height + border_padding
                        adaptive_height = max(150, min(calculated_height, 600))
                        
                        # Enable pagination only if there are more than 10 rows
                        enable_pagination = num_rows > 10
                        
                        # Create AG Grid table component with adaptive sizing
                        # Use message_id if available, otherwise use msg_idx for unique ID
                        table_id = msg.get("message_id") or f"msg_{msg_idx}"
                        table_component = dag.AgGrid(
                            id={"type": "ag-grid-table", "index": table_id},
                            rowData=df.to_dict("records"),
                            columnDefs=columnDefs,
                            defaultColDef={
                                "flex": 1,
                                "minWidth": 100,
                                "maxWidth": 400,  # Limit max width so columns don't get too wide
                                "sortable": True,
                                "filter": True,
                                "resizable": True,
                            },
                            dashGridOptions={
                                "pagination": enable_pagination,
                                "paginationPageSize": 10,
                                "animateRows": False,
                                "rowSelection": "multiple",
                                "domLayout": "normal",  # Use normal layout for adaptive sizing
                            },
                            style={"height": f"{adaptive_height}px", "width": "100%", "maxWidth": "100%"},
                            className="ag-theme-alpine",
                        )

                        # Get the text before and after the table for context
                        before_table = text[:text.find(start_marker)].strip()
                        after_table = text[text.find(end_marker) + len(end_marker):].strip()
                        
                        # Remove suggested questions marker from before_table if present (safety check)
                        if "__SUGGESTED_QUESTIONS__" in before_table:
                            before_table = before_table[:before_table.find("__SUGGESTED_QUESTIONS__")].strip()
                        
                        # Extract SQL from after_table if it contains Show SQL details
                        sql_code = None
                        sql_text_remaining = after_table
                        if "<details><summary>Show SQL</summary>" in after_table:
                            import re
                            sql_match = re.search(
                                r'<details><summary>Show SQL</summary>\s*<pre><code>(.*?)</code></pre>\s*</details>',
                                after_table,
                                re.DOTALL
                            )
                            if sql_match:
                                # Decode HTML entities to display proper characters
                                sql_code = html_lib.unescape(sql_match.group(1))
                                # Remove SQL details from after_table
                                sql_text_remaining = re.sub(
                                    r'<details><summary>Show SQL</summary>.*?</details>',
                                    '',
                                    after_table,
                                    flags=re.DOTALL
                                ).strip()
                        
                        # Create Show SQL button with collapse
                        show_sql_button = None
                        if sql_code:
                            # Use message_id if available, otherwise use msg_idx for unique ID
                            # This ensures each button has a stable, unique identifier
                            sql_button_id = msg.get("message_id") or f"msg_{msg_idx}"
                            show_sql_id = {"type": "show-sql-collapse", "index": sql_button_id}
                            show_sql_button = html.Div([
                                dbc.Button(
                                    [html.I(className="fas fa-code me-1"), "Show SQL"],
                                    id={"type": "show-sql-toggle", "index": sql_button_id},
                                    color="secondary",
                                    size="sm",
                                    outline=True,
                                    className="me-2",
                                ),
                                dbc.Collapse(
                                    html.Pre(
                                        sql_code,
                                        style={
                                            "background": "#f8f9fa",
                                            "padding": "12px",
                                            "borderRadius": "4px",
                                            "overflow": "auto",
                                            "fontSize": "0.85rem",
                                            "marginTop": "8px",
                                        }
                                    ),
                                    id=show_sql_id,
                                    is_open=False,
                                )
                            ])
                        
                        # Download CSV button
                        csv_uri = "data:text/csv;charset=utf-8," + urllib.parse.quote(
                            df.to_csv(index=False)
                        )
                        download_link = html.A(
                            [html.I(className="fas fa-download me-1"), "Download CSV"],
                            href=csv_uri,
                            download="result.csv",
                            className="btn btn-sm btn-primary",
                        )
                        
                        # Create button container with Show SQL (left) and Download CSV (right)
                        button_container = html.Div(
                            [
                                show_sql_button if show_sql_button else html.Div(),
                                download_link,
                            ],
                            style={
                                "display": "flex",
                                "justifyContent": "space-between" if show_sql_button else "flex-end",
                                "alignItems": "center",
                                "marginBottom": "8px",
                                "gap": "8px",
                            }
                        )
                        
                        # Render context text if any
                        context_elements = []
                        if before_table:
                            context_elements.append(
                                html.Div(
                                    dcc.Markdown(
                                        before_table,
                                        className="chat-message assistant-message",
                                        dangerously_allow_html=True,
                                    ),
                                    className="assistant-container mb-2",
                                )
                            )
                        
                        # Add the interactive table
                        # Create table container content
                        table_content = [
                            button_container,
                            table_component,
                        ]
                        
                        # Add feedback buttons for assistant messages with message_id
                        if msg.get("message_id") and msg.get("conversation_id"):
                            feedback_buttons = self._create_feedback_buttons(msg["message_id"], msg["conversation_id"])
                            table_content.append(feedback_buttons)
                        
                        context_elements.append(
                            html.Div(
                                table_content,
                                className="assistant-container mb-2",
                                style={"position": "relative", "marginTop": "2rem"},
                            )
                        )
                        
                        # Store the table data for graph creation
                        try:
                            df_dict = {
                                'data': df.to_dict('records'),
                                'columns': df.columns.tolist(),
                                'timestamp': pd.Timestamp.now().isoformat()
                            }
                            # This will be handled by the callback that monitors chat history
                        except Exception as e:
                            print(f"Error preparing table data for graphs: {e}")
                        
                        # Check for suggested questions marker and remove it from display text
                        questions_to_display = []
                        if "__SUGGESTED_QUESTIONS__" in text and "__END_QUESTIONS__" in text:
                            start_marker = "__SUGGESTED_QUESTIONS__"
                            end_marker = "__END_QUESTIONS__"
                            start_idx = text.find(start_marker)
                            end_idx = text.find(end_marker) + len(end_marker)
                            
                            # Remove marker from sql_text_remaining
                            if sql_text_remaining and start_marker in sql_text_remaining:
                                sql_text_remaining = sql_text_remaining[:sql_text_remaining.find(start_marker)].strip()
                            
                            # Extract questions
                            questions_start = start_idx + len(start_marker)
                            questions_end = text.find(end_marker)
                            if questions_start < questions_end:
                                questions_json = text[questions_start:questions_end]
                                try:
                                    questions_to_display = json.loads(questions_json)
                                except (json.JSONDecodeError, Exception) as e:
                                    print(f"Error parsing suggested questions: {e}")
                        
                        # Render text after table if any (excluding SQL which is now in button and marker)
                        if sql_text_remaining:
                            context_elements.append(
                                html.Div(
                                    dcc.Markdown(
                                        sql_text_remaining,
                                        className="chat-message assistant-message",
                                        dangerously_allow_html=True,
                                    ),
                                    className="assistant-container mb-2",
                                )
                            )
                        
                        # Display suggested questions buttons if any
                        if questions_to_display:
                            suggestion_buttons = []
                            # Use message_id if available, otherwise use msg_idx for unique ID
                            question_base_id = msg.get("message_id") or f"msg_{msg_idx}"
                            for i, question in enumerate(questions_to_display):
                                suggestion_buttons.append(
                                    dbc.Button(
                                        [html.I(className="fas fa-lightbulb me-2"), question],
                                        id={"type": "suggested-question-btn", "index": f"{question_base_id}_{i}"},
                                        color="info",
                                        outline=True,
                                        size="sm",
                                        className="me-2 mb-2",
                                        style={
                                            "borderRadius": "20px",
                                            "border": "2px solid #17a2b8",
                                            "color": "#17a2b8",
                                            "fontWeight": "500",
                                            "transition": "all 0.3s ease"
                                        }
                                    )
                                )
                            
                            # Add suggestions section to the rendered content
                            context_elements.append(
                                html.Div([
                                    html.Hr(style={"borderColor": "#e9ecef", "margin": "1rem 0"}),
                                    html.H6(
                                        [html.I(className="fas fa-question-circle me-2"), "Suggested follow-up questions:"],
                                        style={"color": "#17a2b8", "fontWeight": "600", "marginBottom": "0.75rem"}
                                    ),
                                    html.Div(suggestion_buttons, style={"display": "flex", "flexWrap": "wrap", "gap": "8px"})
                                ], className="suggested-questions-container", style={"marginTop": "1rem", "padding": "1rem", "background": "#f8f9fa", "borderRadius": "10px"})
                            )
                        
                        rendered.extend(context_elements)
                        continue
                        
                    except (json.JSONDecodeError, Exception) as e:
                        # Fallback to regular text if parsing fails
                        pass

            # ── fallback to plain bubble ─────────────────────────────────
            bubble_class = (
                "bg-primary text-white"
                if msg["role"] == "user"
                else "assistant-bubble"
            )
            
            # Check for suggested questions marker in text and remove it from display
            display_text = text
            suggested_questions_element = None
            if "__SUGGESTED_QUESTIONS__" in text and "__END_QUESTIONS__" in text:
                start_marker = "__SUGGESTED_QUESTIONS__"
                end_marker = "__END_QUESTIONS__"
                start_idx = text.find(start_marker)
                end_idx = text.find(end_marker) + len(end_marker)
                
                # Extract text before suggested questions marker
                display_text = text[:start_idx].strip()
                
                # Extract questions
                questions_start = start_idx + len(start_marker)
                questions_end = text.find(end_marker)
                if questions_start < questions_end:
                    questions_json = text[questions_start:questions_end]
                    try:
                        questions = json.loads(questions_json)
                        
                        # Create suggestion buttons
                        suggestion_buttons = []
                        # Use message_id if available, otherwise use msg_idx for unique ID
                        question_base_id = msg.get("message_id") or f"msg_{msg_idx}"
                        for i, question in enumerate(questions):
                            suggestion_buttons.append(
                                dbc.Button(
                                    [html.I(className="fas fa-comment-dots me-2"), question],
                                    id={"type": "suggested-question-btn", "index": f"{question_base_id}_{i}"},
                                    color="info",
                                    outline=True,
                                    size="sm",
                                    className="me-2 mb-2",
                                    style={
                                        "borderRadius": "20px",
                                        "border": "2px solid #17a2b8",
                                        "color": "#17a2b8",
                                        "fontWeight": "500",
                                        "transition": "all 0.3s ease"
                                    }
                                )
                            )
                        
                        # Create suggestions section
                        if suggestion_buttons:
                            suggested_questions_element = html.Div([
                                html.Hr(style={"borderColor": "#e9ecef", "margin": "1rem 0"}),
                                html.H6(
                                    [html.I(className="fas fa-question-circle me-2"), "Suggested follow-up questions:"],
                                    style={"color": "#17a2b8", "fontWeight": "600", "marginBottom": "0.75rem"}
                                ),
                                html.Div(suggestion_buttons, style={"display": "flex", "flexWrap": "wrap", "gap": "8px"})
                            ], className="suggested-questions-container", style={"marginTop": "1rem", "padding": "1rem", "background": "#f8f9fa", "borderRadius": "10px"})
                    except (json.JSONDecodeError, Exception) as e:
                        print(f"Error parsing suggested questions: {e}")
            
            # Create the message content
            message_content = [
                dcc.Markdown(
                    display_text,
                    className=f"chat-message {bubble_class}",
                    dangerously_allow_html=True,
                )
            ]
            
            # Add suggested questions if present
            if suggested_questions_element:
                message_content.append(suggested_questions_element)
            
            # Add feedback buttons for assistant messages
            if msg["role"] == "assistant" and msg.get("message_id") and msg.get("conversation_id"):
                message_id = msg["message_id"]
                conversation_id = msg["conversation_id"]
                
                feedback_buttons = self._create_feedback_buttons(message_id, conversation_id)
                message_content.append(feedback_buttons)
            
            rendered.append(
                html.Div(
                    message_content,
                    className=f"{msg['role']}-container mb-2",
                )
            )

        return rendered

    def _typing_indicator(self):
        return html.Div([
            dbc.Spinner(color="warning", size="sm", spinner_class_name="me-2"),
            dcc.Markdown("Chatbot is thinking...", className="chat-message assistant-message"),
        ], className="assistant-container")

    def _create_feedback_buttons(self, message_id: str, conversation_id: str):
        """Create feedback buttons for a specific message."""
        return html.Div([
            html.Div([
                # Thumb up button
                dbc.Button(
                    html.I(className="fas fa-thumbs-up"),
                    id={"type": "feedback-btn", "rating": "POSITIVE", "msg_id": message_id, "conv_id": conversation_id},
                    color="light",
                    size="sm",
                    className="feedback-btn me-2",
                    outline=True
                ),
                # Thumb down button  
                dbc.Button(
                    html.I(className="fas fa-thumbs-down"),
                    id={"type": "feedback-btn", "rating": "NEGATIVE", "msg_id": message_id, "conv_id": conversation_id},
                    color="light", 
                    size="sm",
                    className="feedback-btn me-2",
                    outline=True
                ),
                # Request review button
                dbc.Button(
                    [html.I(className="fas fa-flag me-1"), "Request review"],
                    id={"type": "feedback-btn", "rating": "NONE", "msg_id": message_id, "conv_id": conversation_id},
                    color="light",
                    size="sm", 
                    className="feedback-btn",
                    outline=True
                ),
            ], className="feedback-buttons d-flex align-items-center mt-2"),
            
            # Negative comment modal (initially hidden)
            dbc.Collapse([
                html.Div([
                    dbc.Textarea(
                        placeholder="Tell us what went wrong (optional)",
                        id={"type": "negative-comment", "msg_id": message_id},
                        className="mb-2",
                        rows=3
                    ),
                    html.Div([
                        dbc.Button(
                            "Cancel",
                            id={"type": "negative-cancel", "msg_id": message_id},
                            color="secondary",
                            size="sm",
                            className="me-2"
                        ),
                        dbc.Button(
                            "Submit feedback", 
                            id={"type": "negative-send", "msg_id": message_id},
                            color="danger",
                            size="sm"
                        )
                    ], className="d-flex")
                ], className="negative-modal p-3 mt-2 border rounded bg-light")
            ], id={"type": "negative-collapse", "msg_id": message_id}, is_open=False),
            
            # Review modal (initially hidden)
            dbc.Collapse([
                html.Div([
                    dbc.Textarea(
                        placeholder="Add a comment for the space manager (optional)",
                        id={"type": "review-comment", "msg_id": message_id},
                        className="mb-2",
                        rows=3
                    ),
                    html.Div([
                        dbc.Button(
                            "Cancel",
                            id={"type": "review-cancel", "msg_id": message_id},
                            color="secondary",
                            size="sm",
                            className="me-2"
                        ),
                        dbc.Button(
                            "Send for review", 
                            id={"type": "review-send", "msg_id": message_id},
                            color="primary",
                            size="sm"
                        )
                    ], className="d-flex")
                ], className="review-modal p-3 mt-2 border rounded bg-light")
            ], id={"type": "review-collapse", "msg_id": message_id}, is_open=False)
        ])

    # ───────────────────────── CSS INJECTION ──────────────────────
    def _inject_css(self):
        css = """
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        body { 
            font-family: 'Inter', sans-serif; 
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 50%, #dee2e6 100%); 
            color: #2c3e50; 
            overflow: hidden; 
            margin: 0;
            padding: 0;
        }

        /* Enhanced chat container backgrounds */
        .chat-card { 
            background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%) !important; 
            border: none !important; 
            border-radius: 20px !important;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1) !important;
            flex: 1;
            min-height: 0;
            margin-bottom: 0 !important;
        }
        
        .chat-card .card-body { 
            background: transparent !important; 
            border-radius: 20px !important;
            padding: 2rem !important;
            display: flex;
            flex-direction: column;
            height: 100%;
            min-height: 0;
        }

        /* Enhanced scrollable history */
        .chat-history { 
            background: transparent !important; 
            color: #2c3e50 !important; 
            padding: 1rem 0 !important;
            flex: 1;
            overflow-y: auto !important;
            min-height: 0;
        }

        /* Enhanced chat bubbles */
        .user-container .chat-message { 
            background: linear-gradient(135deg, #1976D2 0%, #1565C0 100%) !important; 
            color: #ffffff !important; 
            border-radius: 20px 20px 5px 20px !important;
            padding: 15px 20px !important;
            margin: 10px 0 !important;
            box-shadow: 0 4px 15px rgba(215,30,40,0.2) !important;
            font-weight: 500 !important;
        }
        
        .assistant-container .chat-message { 
            background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%) !important; 
            color: #2c3e50 !important; 
            border-radius: 20px 20px 20px 5px !important;
            padding: 15px 20px !important;
            margin: 10px 0 !important;
            box-shadow: 0 4px 15px rgba(0,0,0,0.08) !important;
            border: 1px solid #e9ecef !important;
            font-weight: 400 !important;
        }

        /* Enhanced spacing & shadows */
        .message-container { 
            margin-bottom: 1.5rem; 
            box-shadow: 0 4px 20px rgba(0,0,0,0.08) !important; 
        }

        /* Markdown wrapper styling */
        .markdown-wrapper { 
            background: transparent !important; 
        }

        /* Enhanced table styling */
        .table { 
            width: 100%; 
            border-collapse: collapse; 
            font-size: 0.9rem; 
            background: #ffffff !important; 
            border-radius: 10px !important;
            overflow: hidden !important;
            box-shadow: 0 4px 20px rgba(0,0,0,0.1) !important;
        }
        
        .table th, .table td { 
            border: 1px solid #e9ecef !important; 
            padding: 12px 15px !important; 
        }
        
        .table thead th { 
            background: linear-gradient(135deg, #6c757d 0%, #5a6268 100%) !important; 
            color: #ffffff !important; 
            font-weight: 600 !important;
            text-transform: uppercase !important;
            letter-spacing: 0.5px !important;
        }
        
        .table-striped tbody tr:nth-of-type(odd) { 
            background: #f8f9fa !important; 
        }
        
        .table-striped tbody tr:nth-of-type(even) { 
            background: #ffffff !important; 
        }

        /* AG Grid Theme Customization - Sleek and Modern */
        .ag-theme-alpine {
            --ag-background-color: #ffffff;
            --ag-header-background-color: #f8f9fa;
            --ag-odd-row-background-color: #f8f9fa;
            --ag-row-hover-color: #e9ecef;
            --ag-border-color: #dee2e6;
            --ag-header-foreground-color: #495057;
            --ag-foreground-color: #212529;
            --ag-font-size: 14px;
            --ag-font-family: 'Inter', sans-serif;
            --ag-cell-horizontal-padding: 12px;
            border-radius: 8px !important;
            overflow: hidden !important;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08) !important;
        }

        .ag-theme-alpine .ag-header {
            border-bottom: 1px solid #dee2e6 !important;
        }

        .ag-theme-alpine .ag-header-cell {
            font-weight: 600 !important;
            padding: 8px 12px !important;
            font-size: 0.875rem !important;
        }

        .ag-theme-alpine .ag-cell {
            padding: 6px 12px !important;
            font-size: 0.875rem !important;
            line-height: 1.5 !important;
        }

        .ag-theme-alpine .ag-root-wrapper {
            border-radius: 8px !important;
            border: 1px solid #dee2e6 !important;
        }

        .ag-theme-alpine .ag-row {
            border-bottom: 1px solid #dee2e6 !important;
        }

        .ag-theme-alpine .ag-paging-panel {
            border-top: 1px solid #dee2e6 !important;
            padding: 8px 12px !important;
            font-size: 0.875rem !important;
        }

        .ag-theme-alpine .ag-row-hover {
            background-color: #e9ecef !important;
        }

        /* Numeric columns right-aligned */
        .ag-theme-alpine .ag-cell.ag-right-aligned-cell {
            text-align: right !important;
            font-family: 'SF Mono', 'Monaco', 'Menlo', monospace !important;
        }

        /* Enhanced chat history table */
        .chat-history table { 
            width: 100%; 
            border-collapse: collapse; 
            font-size: 0.9rem; 
            border-radius: 10px !important;
            overflow: hidden !important;
            box-shadow: 0 4px 20px rgba(0,0,0,0.1) !important;
        }
        
        .chat-history table th,
        .chat-history table td { 
            border: 1px solid #e9ecef !important; 
            padding: 12px 15px !important; 
        }
        
        .chat-history table thead th {
            background: linear-gradient(135deg, #6c757d 0%, #5a6268 100%) !important;
            color: #ffffff !important;
            font-weight: 600 !important;
        }
        
        .chat-history table tbody tr:nth-of-type(odd) { 
            background: #f8f9fa !important; 
        }
        
        .chat-history table tbody tr:nth-of-type(even) { 
            background: #ffffff !important; 
        }
        
        .chat-card .card-body { 
            display: flex; 
            flex-direction: column; 
            min-height: 0 !important; 
        }

        /* Enhanced download link styling */
        .download-link { 
            position: relative; 
            z-index: 5; 
        }
        
        /* Enhanced button hover effects */
        .btn:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 6px 20px rgba(0,0,0,0.15) !important;
            transition: all 0.3s ease !important;
        }
        
        /* Enhanced dropdown styling */
        .Select-control {
            border-radius: 10px !important;
            border: 2px solid #e9ecef !important;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05) !important;
        }
        
        .Select-control:hover {
            border-color: #1976D2 !important;
            box-shadow: 0 4px 15px rgba(215,30,40,0.1) !important;
        }
        
        /* Enhanced scrollbar styling */
        .chat-history::-webkit-scrollbar {
            width: 8px;
        }
        
        .chat-history::-webkit-scrollbar-track {
            background: #f1f1f1;
            border-radius: 10px;
        }
        
        .chat-history::-webkit-scrollbar-thumb {
            background: #1976D2;
            border-radius: 10px;
        }
        
        .chat-history::-webkit-scrollbar-thumb:hover {
            background: #1565C0;
        }
        
        /* Enhanced input styling */
        .form-control:focus {
            border-color: #1976D2 !important;
            box-shadow: 0 0 0 0.2rem rgba(215,30,40,0.25) !important;
        }
        
        /* Enhanced sidebar toggle button */
        .sidebar-toggle-button {
            transition: all 0.3s ease !important;
        }
        
        .sidebar-toggle-button:hover {
            transform: rotate(90deg) !important;
            box-shadow: 0 6px 20px rgba(215,30,40,0.4) !important;
        }
        
        /* Enhanced markdown content */
        .chat-message h1, .chat-message h2, .chat-message h3, 
        .chat-message h4, .chat-message h5, .chat-message h6 {
            color: #1976D2 !important;
            font-weight: 600 !important;
            margin-top: 1.5rem !important;
            margin-bottom: 1rem !important;
        }
        
        .chat-message p {
            line-height: 1.6 !important;
            margin-bottom: 1rem !important;
        }
        
        .chat-message code {
            background: #f8f9fa !important;
            color: #1976D2 !important;
            padding: 2px 6px !important;
            border-radius: 4px !important;
            font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace !important;
        }
        
        .chat-message pre {
            background: #2c3e50 !important;
            color: #ecf0f1 !important;
            padding: 1rem !important;
            border-radius: 8px !important;
            overflow-x: auto !important;
        }
        
        .chat-message blockquote {
            border-left: 4px solid #1976D2 !important;
            padding-left: 1rem !important;
            margin: 1rem 0 !important;
            font-style: italic !important;
            color: #666 !important;
        }
        
        /* Graph modal styling */
        .modal-content {
            border-radius: 15px !important;
            border: none !important;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2) !important;
        }
        
        .modal-header {
            background: linear-gradient(135deg, #1976D2 0%, #1565C0 100%) !important;
            color: white !important;
            border-radius: 15px 15px 0 0 !important;
            border-bottom: none !important;
        }
        
        .modal-title {
            font-weight: 600 !important;
            font-size: 1.3rem !important;
        }
        
        .modal-body {
            padding: 2rem !important;
        }
        
        .modal-footer {
            border-top: 1px solid #e9ecef !important;
            padding: 1rem 2rem !important;
        }
        
        /* Graph styling within chat history */
        .assistant-container .dash-graph {
            border-radius: 10px !important;
            overflow: hidden !important;
            box-shadow: 0 4px 20px rgba(0,0,0,0.1) !important;
            margin: 1rem 0 !important;
        }
        
        .assistant-container h4 {
            color: #1976D2 !important;
            text-align: center !important;
            margin-bottom: 1rem !important;
            font-weight: 600 !important;
        }

        /* Feedback buttons styling */
        .feedback-buttons {
            margin-top: 0.5rem !important;
            padding-top: 0.5rem !important;
            border-top: 1px solid #e9ecef !important;
        }
        
        .feedback-btn {
            transition: all 0.2s ease !important;
            border-radius: 20px !important;
            font-size: 0.875rem !important;
            padding: 0.375rem 0.75rem !important;
        }
        
        .feedback-btn:hover {
            transform: translateY(-1px) !important;
            box-shadow: 0 4px 8px rgba(0,0,0,0.15) !important;
        }
        
        .feedback-btn i {
            font-size: 0.875rem !important;
        }
        
        .review-modal {
            background: #f8f9fa !important;
            border: 1px solid #dee2e6 !important;
            border-radius: 10px !important;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1) !important;
        }
        
        .negative-modal {
            background: #fff5f5 !important;
            border: 1px solid #fed7d7 !important;
            border-radius: 10px !important;
            box-shadow: 0 4px 12px rgba(220,38,38,0.1) !important;
        }
        
        /* Enhanced dropdown styling for graph modal */
        .modal-body .Select-control {
            border-radius: 8px !important;
            border: 2px solid #e9ecef !important;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05) !important;
            transition: all 0.3s ease !important;
        }
        
        .modal-body .Select-control:hover {
            border-color: #1976D2 !important;
            box-shadow: 0 4px 15px rgba(215,30,40,0.1) !important;
        }
        
        .modal-body .Select-control:focus {
            border-color: #1976D2 !important;
            box-shadow: 0 0 0 0.2rem rgba(215,30,40,0.25) !important;
        }
        
        /* Graph preview styling */
        #graph-preview-container {
            border: 2px dashed #e9ecef !important;
            border-radius: 10px !important;
            padding: 1rem !important;
            background: #f8f9fa !important;
            min-height: 200px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }
        
        #graph-preview-container .dash-graph {
            width: 100% !important;
            height: 100% !important;
        }
        
        /* Suggested questions styling */
        .suggested-questions-container {
            animation: fadeIn 0.4s ease-in;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .suggested-questions-container button:hover {
            background-color: #17a2b8 !important;
            color: white !important;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(23, 162, 184, 0.3) !important;
        }
        
        .suggested-questions-container h6 {
            font-size: 1rem !important;
            margin-bottom: 0.75rem !important;
        }
        
        .suggested-questions-container button {
            text-align: left !important;
            white-space: normal !important;
            word-wrap: break-word !important;
            line-height: 1.4 !important;
        }
        
        /* Sample questions (empty state) styling */
        .btn-info.btn-outline:hover {
            background-color: #1976D2 !important;
            color: white !important;
            border-color: #1976D2 !important;
            transform: translateY(-3px) !important;
            box-shadow: 0 6px 20px rgba(215, 30, 40, 0.3) !important;
        }
        
        .fa-sparkles {
            animation: sparkle 2s ease-in-out infinite;
        }
        
        @keyframes sparkle {
            0%, 100% { transform: scale(1); opacity: 1; }
            50% { transform: scale(1.1); opacity: 0.8; }
        }
        """
        self.app.index_string = self.app.index_string.replace(
            "</head>", f"<style>{css}</style></head>"
        )

