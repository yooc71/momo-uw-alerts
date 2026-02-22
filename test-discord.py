#!/usr/bin/env python3
"""
Test Discord Webhook
Run this to verify your Discord connection is working!
"""

import asyncio
import aiohttp
import json
from datetime import datetime

async def send_test_message():
    # Your Discord webhook URL
    webhook_url = "https://discord.com/api/webhooks/1463780740733866100/SdkXAPNPRA2jYZatldb7GXMEtB8Gzlxh5EFVhoVbu3zBpCAz2ncVzNis1cIUwNkuPKYU"

    print("🔄 Sending test message to Discord...")
    print("")

    # Create a nice test message
    embed = {
        "title": "🎉 Test Message - Agent is Working!",
        "description": "Your BenV Trading Agent is connected and ready to send signals!",
        "color": 0x00FF00,  # Green
        "fields": [
            {
                "name": "✅ Status",
                "value": "Agent Running Successfully",
                "inline": True
            },
            {
                "name": "📊 Mode",
                "value": "Demo Mode",
                "inline": True
            },
            {
                "name": "🎯 Strategy",
                "value": "STR001 (Strength & Weakness)",
                "inline": True
            },
            {
                "name": "📈 Monitoring",
                "value": "SPY + 9 stocks",
                "inline": True
            },
            {
                "name": "⏰ Scan Interval",
                "value": "Every 5 minutes",
                "inline": True
            },
            {
                "name": "🔔 What's Next",
                "value": "Wait for market hours (9:30 AM ET)",
                "inline": True
            }
        ],
        "footer": {
            "text": f"BenV Trading Agent • Test Message • {datetime.now().strftime('%I:%M:%S %p')}"
        }
    }

    payload = {
        "content": "🤖 **Trading Agent Test - Everything is Working!**",
        "embeds": [embed]
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(webhook_url, json=payload) as response:
                if response.status == 204:
                    print("✅ SUCCESS! Test message sent to Discord!")
                    print("")
                    print("📱 Check your Discord app now!")
                    print("   You should see a green test message")
                    print("   in your 'Trading Signals' server")
                    print("")
                    print("🎉 Discord connection is working perfectly!")
                    return True
                else:
                    print(f"❌ Error: HTTP Status {response.status}")
                    error_text = await response.text()
                    print(f"   Response: {error_text}")
                    return False
    except Exception as e:
        print(f"❌ Error sending message: {e}")
        print("")
        print("Possible issues:")
        print("  • Check your internet connection")
        print("  • Verify webhook URL is correct in config.yaml")
        print("  • Make sure Discord server still exists")
        return False

if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║                                                              ║")
    print("║              🧪 Discord Connection Test                      ║")
    print("║                                                              ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print("")

    result = asyncio.run(send_test_message())

    print("")
    print("═" * 64)

    if result:
        print("✅ Test passed! Discord is ready for trading signals!")
    else:
        print("❌ Test failed. Check the error above.")

    print("═" * 64)
