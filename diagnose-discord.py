#!/usr/bin/env python3
"""
Discord Connection Diagnostics
Run this to figure out why Discord messages aren't working
"""

import asyncio
import aiohttp
import yaml
import sys

async def diagnose():
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║                                                              ║")
    print("║         🔍 Discord Connection Diagnostics                    ║")
    print("║                                                              ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print("")

    # Step 1: Check config file
    print("1️⃣  Checking config.yaml...")
    try:
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)

        webhook_url = config.get('discord', {}).get('webhook_url', '')

        if not webhook_url:
            print("   ❌ No webhook URL found in config!")
            return

        if webhook_url == "YOUR_DISCORD_WEBHOOK_URL_HERE":
            print("   ❌ Webhook URL not configured (still has placeholder)")
            return

        if not webhook_url.startswith('https://discord.com/api/webhooks/'):
            print(f"   ❌ Invalid webhook URL format: {webhook_url[:50]}...")
            return

        print(f"   ✅ Webhook URL found: {webhook_url[:50]}...")

    except Exception as e:
        print(f"   ❌ Error reading config: {e}")
        return

    print("")

    # Step 2: Check internet connection
    print("2️⃣  Testing internet connection...")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get('https://www.google.com', timeout=5) as response:
                if response.status == 200:
                    print("   ✅ Internet connection working")
                else:
                    print(f"   ⚠️  Unexpected status: {response.status}")
    except asyncio.TimeoutError:
        print("   ❌ Connection timeout - check your internet")
        return
    except Exception as e:
        print(f"   ❌ Connection error: {e}")
        return

    print("")

    # Step 3: Test Discord webhook
    print("3️⃣  Testing Discord webhook...")

    payload = {
        "content": "🧪 **Diagnostic Test Message**",
        "embeds": [{
            "title": "✅ Discord Connection Working!",
            "description": "If you see this message, your Discord webhook is working correctly!",
            "color": 0x00FF00,
            "fields": [
                {
                    "name": "🔧 Test Type",
                    "value": "Diagnostic Script",
                    "inline": True
                },
                {
                    "name": "📍 Source",
                    "value": "diagnose-discord.py",
                    "inline": True
                }
            ]
        }]
    }

    try:
        async with aiohttp.ClientSession() as session:
            print(f"   📤 Sending test message to Discord...")
            async with session.post(webhook_url, json=payload, timeout=10) as response:
                print(f"   📊 Response status: {response.status}")

                if response.status == 204:
                    print("   ✅ SUCCESS! Message sent to Discord!")
                    print("")
                    print("   📱 Check your Discord app now!")
                    print("      You should see a green test message.")
                    return True
                elif response.status == 404:
                    print("   ❌ Webhook not found (404)")
                    print("      The webhook URL might be invalid or deleted")
                    print("      Create a new webhook in Discord server settings")
                elif response.status == 401:
                    print("   ❌ Unauthorized (401)")
                    print("      The webhook URL might be incorrect")
                else:
                    error_text = await response.text()
                    print(f"   ❌ Error {response.status}: {error_text}")

                return False

    except asyncio.TimeoutError:
        print("   ❌ Request timed out")
        print("      Discord might be blocked by firewall/proxy")
        return False
    except Exception as e:
        print(f"   ❌ Error sending message: {e}")
        print(f"      Error type: {type(e).__name__}")
        return False

    print("")

async def main():
    success = await diagnose()

    print("")
    print("=" * 64)

    if success:
        print("✅ DIAGNOSIS COMPLETE - Discord is working!")
        print("")
        print("Your trading agent should send Discord alerts successfully.")
        print("If you're not getting signals, the agent might not be finding")
        print("any 75%+ confidence setups (which is normal - selective strategy).")
    else:
        print("❌ DIAGNOSIS COMPLETE - Discord has issues")
        print("")
        print("Possible fixes:")
        print("  1. Check your internet connection")
        print("  2. Verify webhook URL in config.yaml")
        print("  3. Create a new webhook in Discord:")
        print("     Server Settings → Integrations → Webhooks → New")
        print("  4. Check if Discord is blocked by firewall")
        print("  5. Try from a different network (mobile hotspot)")

    print("=" * 64)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(0)
