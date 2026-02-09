#!/bin/bash
# Databricks Asset Bundle Deployment Script
# GenAI Data Assistant

set -e  # Exit on error

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║      Databricks Asset Bundle - Deployment Script              ║"
echo "║      GenAI Data Assistant                                     ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check if Databricks CLI is installed
if ! command -v databricks &> /dev/null; then
    echo "❌ Databricks CLI not found!"
    echo "Install it with: brew install databricks"
    exit 1
fi

echo "✓ Databricks CLI found: $(databricks --version)"
echo ""

# Check authentication
if [ -z "$DATABRICKS_HOST" ] || [ -z "$DATABRICKS_TOKEN" ]; then
    echo "⚠️  DATABRICKS_HOST or DATABRICKS_TOKEN not set"
    echo "   Loading from .env file..."
    
    if [ -f .env ]; then
        export $(cat .env | grep DATABRICKS | xargs)
        echo "✓ Credentials loaded from .env"
    else
        echo "❌ No .env file found and no credentials in environment"
        echo "   Please set DATABRICKS_HOST and DATABRICKS_TOKEN"
        exit 1
    fi
fi

echo "✓ Databricks Host: $DATABRICKS_HOST"
echo ""

# Determine target (default to 'dev')
TARGET=${1:-dev}
echo "🎯 Target environment: $TARGET"

if [ "$TARGET" != "dev" ] && [ "$TARGET" != "prod" ]; then
    echo "❌ Invalid target: $TARGET"
    echo "   Valid targets: dev, prod"
    exit 1
fi
echo ""

# Validate bundle
echo "🔍 Step 1: Validating bundle configuration..."
if databricks bundle validate --target "$TARGET"; then
    echo "✅ Validation passed!"
else
    echo "❌ Validation failed!"
    exit 1
fi
echo ""

# Deploy bundle
echo "🚀 Step 2: Deploying bundle to Databricks..."
if databricks bundle deploy --target "$TARGET"; then
    echo "✅ Deployment successful!"
else
    echo "❌ Deployment failed!"
    exit 1
fi
echo ""

# Show deployment summary
echo "📊 Step 3: Deployment summary..."
databricks bundle summary --target "$TARGET"
echo ""

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║                 ✅ DEPLOYMENT COMPLETE! ✅                     ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "📱 Your app is now deployed!"
echo ""
echo "To access your app:"
echo "  1. Go to your Databricks workspace"
echo "  2. Navigate to: Workspace → Apps"
echo "  3. Find: genai-data-assistant"
echo "  4. Click to open"
echo ""
echo "Or run: databricks bundle summary --target $TARGET"
echo ""

