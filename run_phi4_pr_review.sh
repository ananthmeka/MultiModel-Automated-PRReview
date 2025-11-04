#!/bin/bash

# Quick Start Script for Phi-4 PR Review System

echo "🚀 Starting Phi-4 PR Review System"
echo "=================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama is not installed"
    echo "   Install from: https://ollama.ai/download/mac"
    exit 1
fi

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "⚠️  Ollama is not running. Starting it..."
    ollama serve &
    sleep 3
fi

# Check if Phi-4 is installed
if ! ollama list | grep -q "phi4"; then
    echo "⚠️  Phi-4 model not found. Downloading..."
    echo "   This will take a few minutes (~8GB download)"
    ollama pull phi4
fi

# Install Python dependencies if needed
echo "📦 Installing Python dependencies..."
pip3 install requests > /dev/null 2>&1

# Load configuration if config.sh exists
if [ -f "config.sh" ]; then
    echo "✅ Loading configuration from config.sh"
    source config.sh
else
    echo "⚠️  No config.sh found. You'll be prompted for credentials."
    echo "   Create one with: cp config.example.sh config.sh"
    echo ""
fi

# Run the PR review system
echo ""
echo "🔍 Starting PR review..."
echo ""
python3 phi4_pr_reviewer.py

echo ""
echo "✅ Done!"

