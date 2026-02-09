#!/bin/bash
# Databricks Asset Bundle Cleanup Script
# Removes deployed resources from workspace

set -e

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║      Databricks Asset Bundle - Cleanup Script                 ║"
echo "║      GenAI Data Assistant                                     ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check authentication
if [ -z "$DATABRICKS_HOST" ] || [ -z "$DATABRICKS_TOKEN" ]; then
    echo "Loading credentials from .env..."
    if [ -f .env ]; then
        export $(cat .env | grep DATABRICKS | xargs)
    fi
fi

TARGET=${1:-dev}
echo "🎯 Target: $TARGET"

if [ "$TARGET" != "dev" ] && [ "$TARGET" != "prod" ]; then
    echo "❌ Invalid target: $TARGET"
    echo "   Valid targets: dev, prod"
    exit 1
fi
echo ""

# Show current deployment
echo "📊 Current deployment:"
databricks bundle summary --target "$TARGET" 2>/dev/null || echo "No deployment found"
echo ""

# Ask for confirmation
read -p "❓ Are you sure you want to destroy this deployment? (yes/no): " confirm
if [ "$confirm" != "yes" ]; then
    echo "❌ Cleanup cancelled"
    exit 0
fi

echo ""
echo "🗑️  Destroying bundle deployment..."
if databricks bundle destroy --target "$TARGET" --auto-approve; then
    echo "✅ Deployment destroyed successfully"
else
    echo "❌ Cleanup failed"
    exit 1
fi

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║                 ✅ CLEANUP COMPLETE! ✅                        ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "All deployed resources have been removed from the workspace."
echo ""

