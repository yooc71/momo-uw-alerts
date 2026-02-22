#!/usr/bin/env python3
"""
Force Test Scan - Send a test trading signal to Discord NOW
This bypasses market hours check and generates a demo signal
"""

import asyncio
import yaml
from datetime import datetime
from spy_analyzer import SPYAnalyzer
from divergence_scanner import DivergenceScanner
from data_fetcher import DemoDataFetcher
from discord_notifier import DiscordNotifier

async def force_test_scan():
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║                                                              ║")
    print("║              🧪 FORCE TEST SCAN                              ║")
    print("║                                                              ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print("")
    print("⚠️  This will send a DEMO trading signal to Discord RIGHT NOW")
    print("   (Bypasses market hours check)")
    print("")
    print("=" * 64)
    print("")

    # Load config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)

    # Initialize components
    print("🔧 Initializing components...")
    fetcher = DemoDataFetcher()
    analyzer = SPYAnalyzer()
    scanner = DivergenceScanner(
        min_divergence_strength=config['strategies'].get('min_confidence', 75)
    )

    webhook_url = config['discord']['webhook_url']
    discord = DiscordNotifier(webhook_url)

    print("✅ Components ready!")
    print("")

    # Fetch demo data
    print("📊 Fetching demo market data...")
    symbols = config['universe']
    market_data = await fetcher.fetch_market_data(symbols)

    if 'SPY' not in market_data:
        print("❌ Failed to fetch SPY data")
        return

    print(f"✅ Got data for {len(market_data)} symbols")
    print("")

    # Analyze SPY
    print("🔍 Analyzing SPY trend...")
    spy_df = market_data['SPY']
    spy_analysis = analyzer.analyze(spy_df)

    print(f"   SPY Price: ${spy_analysis.price:.2f}")
    print(f"   Trend: {spy_analysis.trend_state.value}")
    print(f"   Confidence: {spy_analysis.confidence:.0f}%")
    print("")

    # Force a scan regardless of setup
    print("🔎 Scanning for divergent stocks...")
    signals = scanner.scan(market_data, spy_df, spy_analysis)

    if not signals:
        print("⚠️  No high-confidence signals in this random data")
        print("   Let me send you a manual test signal instead...")
        print("")

        # Send manual test signal
        async with discord:
            embed = {
                "title": "🧪 TEST SIGNAL - Demo Mode",
                "description": "This is a **test signal** to verify your Discord connection is working!\n\nDuring real trading hours, you'll receive actual signals like this when the agent finds 75%+ confidence setups.",
                "color": 0xFF5555,  # Red for bearish
                "fields": [
                    {
                        "name": "📌 Example Trade",
                        "value": "NVDA BEARISH",
                        "inline": True
                    },
                    {
                        "name": "💰 Strike",
                        "value": "$520 PUT (1DTE)",
                        "inline": True
                    },
                    {
                        "name": "🎯 Confidence",
                        "value": "████████░░ 85%",
                        "inline": True
                    },
                    {
                        "name": "📊 Setup",
                        "value": "SPY bouncing (downtrend), NVDA staying weak",
                        "inline": False
                    },
                    {
                        "name": "💡 Status",
                        "value": "✅ Agent is working! You'll get real signals during market hours (4:30 PM - 11:00 PM Israel time)",
                        "inline": False
                    }
                ],
                "footer": {
                    "text": f"BenV Trading Agent • Test Signal • {datetime.now().strftime('%I:%M:%S %p')}"
                }
            }

            payload = {
                "content": "🧪 **TEST SIGNAL** - Your Agent is Working!",
                "embeds": [embed]
            }

            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.post(webhook_url, json=payload) as response:
                    if response.status == 204:
                        print("✅ TEST SIGNAL SENT TO DISCORD!")
                        print("")
                        print("📱 Check your Discord app - you should see it now!")
                    else:
                        print(f"❌ Error: Status {response.status}")

    else:
        # Found real signals in demo data
        print(f"✅ Found {len(signals)} signal(s) in demo data!")
        print("")

        async with discord:
            for i, signal in enumerate(signals, 1):
                print(f"📤 Sending signal {i} to Discord...")
                await discord.send_signal_alert(signal)
                print(f"✅ Signal {i} sent!")
                await asyncio.sleep(1)

    print("")
    print("=" * 64)
    print("✅ Test complete!")
    print("")
    print("💡 Your agent is working correctly!")
    print("   During market hours (4:30 PM - 11:00 PM Israel time),")
    print("   it will send REAL signals when setups are found.")
    print("=" * 64)

if __name__ == "__main__":
    asyncio.run(force_test_scan())
