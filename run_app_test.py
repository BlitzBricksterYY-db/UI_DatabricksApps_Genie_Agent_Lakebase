#!/usr/bin/env python
"""
Test script to diagnose startup issues with GenAI Data Assistant
"""
import os
import sys
import socket

def check_port_available(port):
    """Check if a port is available"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', port))
    sock.close()
    return result != 0

def print_header(text):
    """Print a formatted header"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def main():
    print_header("🔍 GenAI Data Assistant - Startup Diagnostics")
    
    # Check port
    port = int(os.getenv("PORT", 8000))
    print(f"\n📍 Port Check: {port}")
    if check_port_available(port):
        print(f"   ✓ Port {port} is available")
    else:
        print(f"   ✗ Port {port} is already in use!")
        print(f"   Try: lsof -i :{port}")
        return False
    
    # Check environment variables
    print_header("🔐 Environment Variables")
    required_vars = {
        'GENIE_SPACE_ID': 'Genie Space ID',
        'DATABRICKS_HOST': 'Databricks Host',
        'VECTOR_SEARCH_NAME': 'Vector Search Index Name',
    }
    
    # Check for either DATABRICKS_TOKEN or (DATABRICKS_CLIENT_ID and DATABRICKS_CLIENT_SECRET)
    has_token = bool(os.getenv('DATABRICKS_TOKEN'))
    has_sp = bool(os.getenv('DATABRICKS_CLIENT_ID')) and bool(os.getenv('DATABRICKS_CLIENT_SECRET'))
    
    all_set = True
    for var, description in required_vars.items():
        value = os.getenv(var)
        if value:
            display_value = value if len(value) < 20 else value[:10] + "..." + value[-10:]
            print(f"   ✓ {var}: {display_value}")
        else:
            print(f"   ✗ {var}: NOT SET")
            all_set = False
    
    if has_token:
        token = os.getenv('DATABRICKS_TOKEN')
        display_token = token[:10] + "..." + token[-10:] if len(token) > 20 else token
        print(f"   ✓ DATABRICKS_TOKEN: {display_token}")
    elif has_sp:
        client_id = os.getenv('DATABRICKS_CLIENT_ID')
        print(f"   ✓ DATABRICKS_CLIENT_ID: {client_id}")
        print(f"   ✓ DATABRICKS_CLIENT_SECRET: ********")
    else:
        print(f"   ✗ DATABRICKS_TOKEN or (CLIENT_ID/SECRET): NOT SET")
        all_set = False
    
    optional_vars = {
        'DEBUG_MODE': 'Debug Mode',
        'PORT': 'Port Number',
    }
    
    print("\n   Optional:")
    for var, description in optional_vars.items():
        value = os.getenv(var)
        if value:
            print(f"   ✓ {var}: {value}")
        else:
            print(f"   - {var}: (not set, using default)")
    
    if not all_set:
        print("\n   ⚠️  Some required environment variables are not set!")
        return False
    
    # Try to import and initialize the app
    print_header("🚀 Application Initialization")
    
    # Unset conflicting environment variables for diagnostics
    if 'DATABRICKS_TOKEN' in os.environ:
        del os.environ['DATABRICKS_TOKEN']
    if 'DATABRICKS_CONFIG_PROFILE' in os.environ:
        del os.environ['DATABRICKS_CONFIG_PROFILE']

    try:
        print("   Loading modules...")
        import dash
        import dash_bootstrap_components as dbc
        from dotenv import load_dotenv
        from DatabricksChatbot import DatabricksChatbot
        print("   ✓ All modules loaded")
        
        print("\n   Creating Dash app...")
        app = dash.Dash(
            __name__,
            external_stylesheets=[dbc.themes.CYBORG, dbc.icons.FONT_AWESOME]
        )
        print("   ✓ Dash app created")
        
        print("\n   Initializing chatbot...")
       # serving_endpoint = os.getenv('SERVING_ENDPOINT', 'genie-endpoint')
       # chatbot = DatabricksChatbot(app, serving_endpoint)
        chatbot = DatabricksChatbot(app) # , serving_endpoint) # currently no use of serving_endpoint in the code
        app.layout = chatbot.layout
        print("   ✓ Chatbot initialized")
        print("   ✓ Layout configured")
        
        print("\n" + "="*70)
        print("  ✅ ALL CHECKS PASSED - APP IS READY!")
        print("="*70)
        
        print(f"\n📱 Open your browser to: http://localhost:{port}")
        print("\nTo start the app, run:")
        print("   python app.py")
        
        return True
        
    except Exception as e:
        print(f"\n   ✗ ERROR during initialization:")
        print(f"     Type: {type(e).__name__}")
        print(f"     Message: {e}")
        
        import traceback
        print("\n   Full traceback:")
        for line in traceback.format_exc().split('\n'):
            if line:
                print(f"     {line}")
        
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
