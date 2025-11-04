#!/bin/bash

# Quick script to test CircuIT API access

echo "🔐 Cisco CircuIT API Access Test"
echo "=================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install requests > /dev/null 2>&1

# Load CircuIT configuration if available
if [ -f "circuit_config.sh" ]; then
    echo "✅ Loading CircuIT configuration from circuit_config.sh"
    source circuit_config.sh
else
    echo "⚠️  No circuit_config.sh found"
    echo ""
    echo "To create it:"
    echo "  1. cp circuit_config.example.sh circuit_config.sh"
    echo "  2. Edit circuit_config.sh with your CircuIT credentials"
    echo ""
    echo "You can still run the test - you'll be prompted for credentials."
    echo ""
fi

# Run the test
echo "🚀 Running CircuIT API access test..."
echo ""
python3 test_circuit_access.py

echo ""
echo "✅ Test completed!"

