#!/bin/bash

# Multi-Model PR Review System Launcher

echo "🚀 Multi-Model PR Review System"
echo "================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt > /dev/null 2>&1

# Load GitHub configuration
if [ -f "config.sh" ]; then
    echo "✅ Loading GitHub configuration"
    source config.sh
else
    echo "⚠️  No config.sh found (GitHub credentials)"
    echo "   Create with: cp config.example.sh config.sh"
fi

# Load CircuIT configuration
if [ -f "circuit_config.sh" ]; then
    echo "✅ Loading CircuIT configuration"
    source circuit_config.sh
else
    echo "⚠️  No circuit_config.sh found (CircuIT credentials)"
    echo "   Create with: cp circuit_config.example.sh circuit_config.sh"
fi

# Check Ollama (for PHI-4)
if command -v ollama &> /dev/null; then
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "✅ Ollama is running"
    else
        echo "⚠️  Ollama not running. Starting..."
        ollama serve &
        sleep 2
    fi
else
    echo "⚠️  Ollama not installed (PHI-4 will be disabled)"
fi

echo ""
echo "🔍 Starting Multi-Model PR Review System..."
echo ""

# Run the orchestrator
python3 orchestrator.py

echo ""
echo "✅ Done!"

