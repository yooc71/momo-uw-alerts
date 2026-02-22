#!/bin/bash

# 🚀 START Discord Alert Monitor
# Double-click this file to start monitoring alerts

echo ""
echo "╔════════════════════════════════════════╗"
echo "║   🚀 STARTING ALERT MONITOR           ║"
echo "╔════════════════════════════════════════╗"
echo ""

# Get the directory where this script is located
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

# Check if config exists
if [ ! -f "config.yaml" ]; then
    echo "❌ Error: config.yaml not found!"
    exit 1
fi

echo "✅ Config found"
echo "✅ Starting alert monitoring..."
echo ""
echo "📡 Watching: momo_alerts_queue.json"
echo "🔔 Sending to: Discord"
echo ""
echo "⏸️  Press Ctrl+C to stop"
echo ""
echo "════════════════════════════════════════"
echo ""

# Run the alert sender
python3 momo_alert_sender.py

echo ""
echo "🛑 Alert monitor stopped"
