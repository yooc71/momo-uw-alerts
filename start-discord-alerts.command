#!/bin/bash

# Start Discord Alert Sender for Momo/UW Monitoring
# Double-click this file to run

echo "🚀 Starting Discord Alert Sender..."
echo ""

# Get the directory where this script is located
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Change to that directory
cd "$DIR"

echo "📂 Working directory: $DIR"
echo ""

# Check if config.yaml exists
if [ ! -f "config.yaml" ]; then
    echo "❌ Error: config.yaml not found!"
    echo "Make sure you're in the trading-agent-live directory"
    exit 1
fi

# Check if momo_alert_sender.py exists
if [ ! -f "momo_alert_sender.py" ]; then
    echo "❌ Error: momo_alert_sender.py not found!"
    exit 1
fi

echo "✅ Found config.yaml and momo_alert_sender.py"
echo ""
echo "🔔 Starting alert monitoring..."
echo "   - Watching: momo_alerts_queue.json"
echo "   - Will send alerts to Discord automatically"
echo "   - Press Ctrl+C to stop"
echo ""
echo "================================================"
echo ""

# Run the alert sender
python3 momo_alert_sender.py

echo ""
echo "🛑 Alert sender stopped"
