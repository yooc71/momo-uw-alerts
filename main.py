"""
Main Trading Agent - BenV Options Strategy Automation
Scans market every 5 minutes for trading signals
"""

import asyncio
import yaml
import logging
from pathlib import Path
from datetime import datetime, time
import sys
import pytz

# Import our modules
from spy_analyzer import SPYAnalyzer, TrendState
from divergence_scanner import DivergenceScanner
from data_fetcher import create_data_fetcher
from discord_notifier import DiscordNotifier

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler('trading_agent.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class TradingAgent:
    """
    Main trading agent orchestrator
    """

    def __init__(self, config_path: str = 'config.yaml'):
        """Initialize trading agent with configuration"""

        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        logger.info("=" * 60)
        logger.info("🤖 BenV Trading Agent Starting...")
        logger.info("=" * 60)

        # Initialize components
        self.spy_analyzer = SPYAnalyzer()
        self.divergence_scanner = DivergenceScanner(
            min_divergence_strength=self.config['strategies'].get('min_confidence', 60)
        )

        # Data fetcher
        use_demo = self.config.get('data', {}).get('demo_mode', False)
        self.data_fetcher = create_data_fetcher(
            use_demo=use_demo,
            host=self.config['ibkr'].get('host', '127.0.0.1'),
            port=self.config['ibkr']['port'],
            client_id=self.config['ibkr']['client_id']
        )

        # Discord notifier
        webhook_url = self.config['discord']['webhook_url']
        self.discord = DiscordNotifier(webhook_url)

        # State
        self.scan_count = 0
        self.signals_today = 0
        self.high_confidence_signals = 0
        self.running = False

    async def initialize(self):
        """Initialize connections"""
        logger.info("🔌 Connecting to data source...")

        connected = await self.data_fetcher.connect()

        if not connected:
            logger.error("❌ Failed to connect to data source")
            logger.info("💡 TIP: Make sure IBKR TWS or Gateway is running")
            logger.info("💡 TIP: Or set demo_mode: true in config.yaml for testing")
            return False

        logger.info("✅ Connected successfully!")

        # Send startup notification to Discord
        async with self.discord:
            await self.discord.send_startup_message()

        return True

    def is_market_hours(self) -> bool:
        """Check if market is open (9:30 AM - 4:00 PM ET)"""
        # Get current time in US Eastern Time
        et_tz = pytz.timezone('US/Eastern')
        now_et = datetime.now(et_tz).time()

        market_open = time(9, 30)
        market_close = time(16, 0)

        return market_open <= now_et <= market_close

    async def scan_market(self):
        """
        Main scanning logic - run every 5 minutes
        """
        self.scan_count += 1
        logger.info(f"\n{'='*60}")
        logger.info(f"🔍 SCAN #{self.scan_count} | {datetime.now().strftime('%H:%M:%S')}")
        logger.info(f"{'='*60}")

        try:
            # Step 1: Fetch data for all symbols
            symbols = self.config['universe']
            logger.info(f"📊 Fetching data for {len(symbols)} symbols...")

            market_data = await self.data_fetcher.fetch_market_data(
                symbols,
                bar_size='5 mins'
            )

            if 'SPY' not in market_data:
                logger.error("❌ No SPY data - skipping scan")
                return

            logger.info(f"✅ Received data for {len(market_data)} symbols")

            # Step 2: Analyze SPY
            logger.info("📈 Analyzing SPY trend...")
            spy_df = market_data['SPY']
            spy_analysis = self.spy_analyzer.analyze(spy_df)

            logger.info(f"   Price: ${spy_analysis.price:.2f}")
            logger.info(f"   Trend: {spy_analysis.trend_state.value}")
            logger.info(f"   Confidence: {spy_analysis.confidence:.0f}%")

            # Step 3: Check if we have a setup
            setup_states = [TrendState.DOWNTREND_BOUNCE, TrendState.UPTREND_PULLBACK]

            if spy_analysis.trend_state not in setup_states:
                logger.info(f"⏸️  No setup - SPY in {spy_analysis.trend_state.value}")
                logger.info("   Waiting for bounce/pullback opportunity...")
                return

            logger.info(f"🎯 SETUP DETECTED: {spy_analysis.trend_state.value}!")

            # Send market update to Discord
            async with self.discord:
                await self.discord.send_market_update(spy_analysis)

            # Step 4: Scan for divergent stocks
            logger.info("🔎 Scanning for divergent stocks...")

            signals = self.divergence_scanner.scan(
                stock_data={k: v for k, v in market_data.items() if k != 'SPY'},
                spy_df=spy_df,
                spy_analysis=spy_analysis
            )

            if not signals:
                logger.info("   No signals found")
                return

            logger.info(f"✅ Found {len(signals)} signal(s)!")

            # Step 5: Send signals to Discord
            async with self.discord:
                for signal in signals:
                    logger.info(f"\n📢 SIGNAL: {signal}")
                    logger.info(f"   Confidence: {signal.confidence:.0f}%")
                    logger.info(f"   Suggested: ${signal.suggested_strike} "
                              f"{'PUT' if signal.direction == 'bearish' else 'CALL'} "
                              f"{signal.suggested_expiration}")

                    # Send to Discord
                    await self.discord.send_signal_alert(signal)

                    # Update counters
                    self.signals_today += 1
                    if signal.confidence >= 80:
                        self.high_confidence_signals += 1

                    # Small delay between alerts
                    await asyncio.sleep(1)

        except Exception as e:
            logger.error(f"❌ Error during scan: {e}", exc_info=True)

            # Send error to Discord
            async with self.discord:
                await self.discord.send_error_alert(str(e))

    async def run(self):
        """Main event loop"""
        self.running = True

        # Initialize
        if not await self.initialize():
            logger.error("Failed to initialize - exiting")
            return

        scan_interval = self.config['data']['scan_interval_seconds']

        logger.info(f"\n🚀 Agent is now running!")
        logger.info(f"⏱️  Scanning every {scan_interval} seconds")
        logger.info(f"📊 Monitoring {len(self.config['universe'])} symbols")
        logger.info(f"🎯 Strategy: STR001 (Strength & Weakness)")
        logger.info(f"\n{'='*60}\n")

        try:
            while self.running:
                # Check if market is open
                if not self.is_market_hours():
                    logger.info("🌙 Market closed - agent sleeping")
                    await asyncio.sleep(300)  # Check every 5 minutes
                    continue

                # Run scan
                await self.scan_market()

                # Wait for next scan
                logger.info(f"\n⏳ Next scan in {scan_interval} seconds...\n")
                await asyncio.sleep(scan_interval)

        except KeyboardInterrupt:
            logger.info("\n👋 Shutting down gracefully...")

        finally:
            self.cleanup()

    def cleanup(self):
        """Clean up resources"""
        logger.info("🧹 Cleaning up...")

        # Disconnect data fetcher
        if hasattr(self.data_fetcher, 'disconnect'):
            self.data_fetcher.disconnect()

        # Send daily summary
        if self.signals_today > 0:
            asyncio.run(self._send_summary())

        logger.info("✅ Shutdown complete")

    async def _send_summary(self):
        """Send daily summary to Discord"""
        async with self.discord:
            await self.discord.send_daily_summary(
                self.signals_today,
                self.high_confidence_signals
            )


def main():
    """Entry point"""
    try:
        agent = TradingAgent(config_path='config.yaml')
        asyncio.run(agent.run())

    except Exception as e:
        logger.error(f"💥 Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
