#!/bin/bash

# Offline Knowledge Assistant - Launcher Script

echo "========================================"
echo "  Offline Knowledge Assistant"
echo "========================================"
echo ""

# Check Python
if ! command -v python &> /dev/null; then
    echo "❌ Python not found. Please install Python 3.8+"
    exit 1
fi

echo "✅ Python found: $(python --version)"

# Check Ollama
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama not found."
    echo "   Install: brew install ollama"
    exit 1
fi

echo "✅ Ollama found"

# Check if Ollama is running
if ! curl -s http://localhost:11434 > /dev/null 2>&1; then
    echo "⚠️  Ollama not running. Starting..."
    ollama serve > /dev/null 2>&1 &
    sleep 2
fi

echo "✅ Ollama running"

# Check if Gemma model is available
if ! ollama list | grep -q "gemma3:4b"; then
    echo "⚠️  Gemma model not found. Pulling..."
    ollama pull gemma3:4b
fi

echo "✅ Gemma model ready"

# Check dependencies
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q -r requirements.txt

echo ""
echo "🚀 Starting Offline Knowledge Assistant..."
echo "   URL: http://localhost:8001"
echo ""
echo "Press Ctrl+C to stop"
echo "========================================"
echo ""

# Run the app
python app.py


