import os, dash, dash_bootstrap_components as dbc
from dotenv import load_dotenv
from DatabricksChatbot import DatabricksChatbot

# Load environment variables
load_dotenv()

# Dash init
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.CYBORG, dbc.icons.FONT_AWESOME]
)

# Pass both required arguments to DatabricksChatbot
chatbot = DatabricksChatbot(app) # , serving_endpoint) # currently no use of serving_endpoint in the code
app.layout = chatbot.layout

if __name__ == "__main__":
    # Databricks Apps sets PORT (usually 5000). Default to 8000 for local runs.
    port = int(os.environ.get("PORT", 8000))
    
    # Get DEBUG_MODE from environment variable (default to False)
    debug_mode = os.getenv("DEBUG_MODE", "false").lower() in ("true", "1", "yes")
    
    if debug_mode:
        print("🐛 DEBUG_MODE enabled - Running with debug=True")
    
    # Listen on all interfaces so the proxy can reach us
    app.run(host="0.0.0.0", port=port, debug=debug_mode)
