#!/bin/bash

# BenV Trading Agent Launcher
# Double-click this file to start the agent!

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                                                              ║"
echo "║          🤖 BenV Trading Agent Launcher                      ║"
echo "║                                                              ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "📂 Working directory: $SCRIPT_DIR"
echo ""

# Check if requirements are installed
echo "🔍 Checking if dependencies are installed..."
if ! python3 -c "import ib_insync" 2>/dev/null; then
    echo "⚙️  Installing dependencies (first time only)..."
    echo "   This will take 1-2 minutes..."
    echo ""
    pip3 install -r requirements.txt
    echo ""
    echo "✅ Dependencies installed!"
    echo ""
else
    echo "✅ Dependencies already installed!"
    echo ""
fi

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                                                              ║"
echo "║                  🚀 STARTING AGENT...                        ║"
echo "║                                                              ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "💡 TIP: Keep this window open while trading!"
echo "🛑 TO STOP: Press Control + C"
echo ""
echo "═══════════════════════════════════════════════════════════════"
echo ""

# Run the agent
python3 main.py
