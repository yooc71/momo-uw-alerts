"""
Discord Notifier - Sends trading signals and alerts to Discord
"""

import aiohttp
import asyncio
from datetime import datetime
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)


class DiscordNotifier:
    """
    Sends rich, formatted alerts to Discord via webhooks
    """

    def __init__(self, webhook_url: str):
        """
        Args:
            webhook_url: Discord webhook URL
                Get from: Server Settings → Integrations → Webhooks
        """
        self.webhook_url = webhook_url
        self.session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()

    async def send_message(self, content: str, embeds: Optional[List[dict]] = None):
        """Send a message to Discord"""
        if not self.session:
            self.session = aiohttp.ClientSession()

        payload = {"content": content}

        if embeds:
            payload["embeds"] = embeds

        try:
            async with self.session.post(self.webhook_url, json=payload) as response:
                if response.status == 204:
                    logger.debug("✅ Discord message sent")
                else:
                    logger.error(f"Discord error: {response.status}")
        except Exception as e:
            logger.error(f"Failed to send Discord message: {e}")

    async def send_signal_alert(self, signal):
        """
        Send a trading signal alert with rich formatting

        Args:
            signal: DivergenceSignal object
        """
        # Determine color based on direction
        color = 0xFF5555 if signal.direction == "bearish" else 0x55FF55  # Red for bearish, green for bullish

        # Create confidence bar
        confidence_bars = "█" * int(signal.confidence / 10)
        confidence_emoji = "🔥" if signal.confidence >= 80 else "⚡" if signal.confidence >= 60 else "💡"

        # Direction emoji
        direction_emoji = "🔻" if signal.direction == "bearish" else "🔺"

        # Build embed
        embed = {
            "title": f"{direction_emoji} {signal.ticker} {signal.direction.upper()} SIGNAL",
            "description": signal.reason,
            "color": color,
            "fields": [
                {
                    "name": "📊 Stock Price",
                    "value": f"${signal.stock_price:.2f}",
                    "inline": True
                },
                {
                    "name": "📈 Stock Change",
                    "value": f"{signal.stock_change_pct:+.2f}%",
                    "inline": True
                },
                {
                    "name": "🎯 SPY Change",
                    "value": f"{signal.spy_change_pct:+.2f}%",
                    "inline": True
                },
                {
                    "name": f"{confidence_emoji} Confidence",
                    "value": f"`{confidence_bars}` {signal.confidence:.0f}%",
                    "inline": False
                },
                {
                    "name": "💰 Suggested Trade",
                    "value": (
                        f"**Option:** ${signal.suggested_strike} {'PUT' if signal.direction == 'bearish' else 'CALL'} "
                        f"({signal.suggested_expiration})\n"
                        f"**Entry:** ${signal.entry_price:.2f}\n"
                        f"**Take Profit:** +{signal.take_profit_pct:.0f}%\n"
                        f"**Stop Loss:** {signal.stop_loss_pct:.0f}%"
                    ),
                    "inline": False
                },
                {
                    "name": "⚡ Divergence Strength",
                    "value": f"{signal.divergence_strength:.0f}/100",
                    "inline": True
                },
                {
                    "name": "🕐 SPY State",
                    "value": signal.spy_state.value.replace('_', ' ').title(),
                    "inline": True
                }
            ],
            "footer": {
                "text": "BenV Trading Agent • STR001"
            },
            "timestamp": datetime.utcnow().isoformat()
        }

        # Send notification
        content = f"🚨 **NEW TRADING SIGNAL** 🚨" if signal.confidence >= 80 else "📢 Trading Signal"

        await self.send_message(content=content, embeds=[embed])

    async def send_market_update(self, spy_analysis):
        """
        Send SPY market analysis update

        Args:
            spy_analysis: SPYAnalysis object
        """
        # Color based on trend
        if "down" in spy_analysis.trend_state.value:
            color = 0xFF5555  # Red
            emoji = "🔴"
        elif "up" in spy_analysis.trend_state.value:
            color = 0x55FF55  # Green
            emoji = "🟢"
        else:
            color = 0xFFAA00  # Orange
            emoji = "🟡"

        embed = {
            "title": f"{emoji} SPY Market Analysis",
            "description": f"**Trend:** {spy_analysis.trend_state.value.replace('_', ' ').title()}",
            "color": color,
            "fields": [
                {
                    "name": "💵 Price",
                    "value": f"${spy_analysis.price:.2f}",
                    "inline": True
                },
                {
                    "name": "📊 EMA 21",
                    "value": f"${spy_analysis.ema_21:.2f}",
                    "inline": True
                },
                {
                    "name": "📈 EMA 55",
                    "value": f"${spy_analysis.ema_55:.2f}",
                    "inline": True
                },
                {
                    "name": "🎯 Confidence",
                    "value": f"{spy_analysis.confidence:.0f}% ({spy_analysis.signal_quality})",
                    "inline": False
                }
            ],
            "timestamp": datetime.utcnow().isoformat()
        }

        if spy_analysis.support_level:
            embed["fields"].append({
                "name": "🛡️ Support",
                "value": f"${spy_analysis.support_level:.2f}",
                "inline": True
            })

        if spy_analysis.resistance_level:
            embed["fields"].append({
                "name": "⚔️ Resistance",
                "value": f"${spy_analysis.resistance_level:.2f}",
                "inline": True
            })

        await self.send_message(content="", embeds=[embed])

    async def send_startup_message(self):
        """Send agent startup notification"""
        embed = {
            "title": "🤖 Trading Agent Started",
            "description": "BenV Options Trading Agent is now monitoring the market!",
            "color": 0x5865F2,  # Discord blurple
            "fields": [
                {
                    "name": "📡 Status",
                    "value": "✅ Connected and scanning",
                    "inline": True
                },
                {
                    "name": "🎯 Strategy",
                    "value": "STR001: Strength & Weakness",
                    "inline": True
                },
                {
                    "name": "⏱️ Scan Interval",
                    "value": "Every 5 minutes",
                    "inline": True
                }
            ],
            "timestamp": datetime.utcnow().isoformat()
        }

        await self.send_message(content="", embeds=[embed])

    async def send_error_alert(self, error_message: str):
        """Send error notification"""
        embed = {
            "title": "⚠️ Error Alert",
            "description": f"```{error_message}```",
            "color": 0xFF0000,
            "timestamp": datetime.utcnow().isoformat()
        }

        await self.send_message(content="🚨 Error detected", embeds=[embed])

    async def send_daily_summary(self, signals_today: int, high_confidence: int):
        """Send end-of-day summary"""
        embed = {
            "title": "📊 Daily Summary",
            "description": "Trading Agent Daily Report",
            "color": 0x5865F2,
            "fields": [
                {
                    "name": "📨 Total Signals",
                    "value": str(signals_today),
                    "inline": True
                },
                {
                    "name": "🔥 High Confidence",
                    "value": str(high_confidence),
                    "inline": True
                },
                {
                    "name": "📅 Date",
                    "value": datetime.now().strftime("%Y-%m-%d"),
                    "inline": True
                }
            ],
            "timestamp": datetime.utcnow().isoformat()
        }

        await self.send_message(content="", embeds=[embed])


# Test function
async def test_discord():
    """Test Discord notifications"""
    # You need to provide your webhook URL here
    webhook_url = "YOUR_WEBHOOK_URL_HERE"

    notifier = DiscordNotifier(webhook_url)

    async with notifier:
        await notifier.send_startup_message()
        logger.info("Test message sent!")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(test_discord())
