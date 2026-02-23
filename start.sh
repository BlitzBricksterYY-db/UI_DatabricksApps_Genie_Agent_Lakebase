#!/bin/bash

# GenAI Data Assistant - Startup Script

echo "🚀 GenAI Data Assistant"
echo "===================================="
echo ""

# Change to project directory
cd "$(dirname "$0")" || exit 1

# Activate virtual environment
echo "📦 Activating virtual environment..."
source .venv/bin/activate || { echo "❌ Failed to activate venv"; exit 1; }
echo "✓ Virtual environment activated"
echo ""

# Check if .env file exists and load it
if [ -f .env ]; then
    echo "📄 Loading .env file..."
    export $(cat .env | grep -v '^#' | xargs)
    echo "✓ .env loaded"
else
    echo "⚠️  .env file not found!"
    echo "   Please create .env with required variables:"
    echo "   - GENIE_SPACE_ID"
    echo "   - DATABRICKS_HOST"
    echo "   - DATABRICKS_TOKEN"
    echo "   - VECTOR_SEARCH_NAME"
    echo ""
fi

# Check environment variables
echo "🔐 Checking environment variables..."
if [ -z "$GENIE_SPACE_ID" ]; then
    echo "   ⚠️  GENIE_SPACE_ID not set"
fi
if [ -z "$DATABRICKS_HOST" ]; then
    echo "   ⚠️  DATABRICKS_HOST not set"
fi
if [ -z "$DATABRICKS_TOKEN" ] && ([ -z "$DATABRICKS_CLIENT_ID" ] || [ -z "$DATABRICKS_CLIENT_SECRET" ]); then
    echo "   ⚠️  Neither DATABRICKS_TOKEN nor DATABRICKS_CLIENT_ID/SECRET set"
fi
if [ -z "$VECTOR_SEARCH_NAME" ]; then
    echo "   ⚠️  VECTOR_SEARCH_NAME not set"
fi

# Set defaults
DEBUG_MODE="${DEBUG_MODE:-false}"
PORT="${PORT:-8000}"

echo "   ✓ DEBUG_MODE: $DEBUG_MODE"
echo "   ✓ PORT: $PORT"
echo ""

# Run diagnostics
echo "🔍 Running diagnostics..."
python run_app_test.py
if [ $? -ne 0 ]; then
    echo "❌ Diagnostics failed!"
    exit 1
fi
echo ""

# Start the app
echo "🌐 Starting application..."
echo "   Open browser: http://localhost:$PORT"
echo "   Press Ctrl+C to stop"
echo ""

# Unset conflicting environment variables that might be in the shell
unset DATABRICKS_TOKEN
unset DATABRICKS_CONFIG_PROFILE

python app.py
