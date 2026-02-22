#!/bin/bash

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "════════════════════════════════════════════════════════════════"
echo "🤖 BenV STR001 Trading Agent"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "📍 Running from: $SCRIPT_DIR"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+"
    read -p "Press Enter to exit..."
    exit 1
fi

echo "🐍 Python: $(python3 --version)"
echo ""

# Check and install dependencies
echo "📦 Checking dependencies..."
python3 -m pip install --quiet --upgrade pip
python3 -m pip install --quiet -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ All dependencies installed"
else
    echo "⚠️  Some dependencies may have issues, but continuing..."
fi

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "🚀 STARTING TRADING AGENT"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "📊 Monitoring: Space & Minerals sectors"
echo "   Space: RKLB, ASTS, LUNR, SATL, SPIR"
echo "   Minerals: RDW, SIDU, TMC, MP, IE"
echo ""
echo "🔔 Discord webhook: CONFIGURED"
echo "📈 IBKR connection: 127.0.0.1:7497"
echo "🔍 Logging: DEBUG mode (detailed output)"
echo ""
echo "⏰ Market Hours: 9:30 AM - 4:00 PM ET"
echo "   (4:30 PM - 11:00 PM Israel Time)"
echo ""
echo "Press Control + C to stop the agent"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Run the agent
python3 main.py

# If the script exits, wait for user
echo ""
echo "════════════════════════════════════════════════════════════════"
echo "Agent stopped"
echo "════════════════════════════════════════════════════════════════"
read -p "Press Enter to close..."
