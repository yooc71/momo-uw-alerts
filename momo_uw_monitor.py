"""
Momo Pro + Unusual Whales Monitor
Integrates with existing trading agent Discord notifier
"""
import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Optional
from discord_notifier import DiscordNotifier

logger = logging.getLogger(__name__)


class FlowSignal:
    """Represents an unusual options flow signal"""
    def __init__(
        self,
        ticker: str,
        premium: float,
        side: str,
        strike: float,
        dte: int,
        stock_price: float,
        size: int,
        direction: str  # 'call' or 'put'
    ):
        self.ticker = ticker
        self.premium = premium
        self.side = side
        self.strike = strike
        self.dte = dte
        self.stock_price = stock_price
        self.size = size
        self.direction = direction
        self.timestamp = datetime.now()


class MomoUWMonitor:
    """Monitors Momo Pro and Unusual Whales for trading signals"""

    def __init__(self, discord: DiscordNotifier):
        self.discord = discord
        self.min_premium = 50000  # $50K minimum (starting loose)
        self.seen_flows = set()  # Track flows we've already alerted

    async def send_flow_alert(
        self,
        signal: FlowSignal,
        catalyst: Optional[str] = None,
        momo_data: Optional[Dict] = None,
        confidence: int = 5
    ):
        """Send formatted flow alert to Discord"""

        # Calculate if strike is ITM/ATM/OTM
        if signal.direction == 'call':
            strike_status = "ITM" if signal.strike < signal.stock_price else "OTM"
            otm_pct = ((signal.strike - signal.stock_price) / signal.stock_price) * 100
        else:
            strike_status = "ITM" if signal.strike > signal.stock_price else "OTM"
            otm_pct = ((signal.stock_price - signal.strike) / signal.stock_price) * 100

        # Determine trade type based on DTE
        if signal.dte <= 7:
            trade_type = "SPIKE"
        elif signal.dte <= 45:
            trade_type = "SWING"
        else:
            trade_type = "LONG"

        # Build alert message
        alert_parts = [
            f"🔥 **{'STRONG PLAY' if confidence >= 7 else 'SIGNAL'}** - {signal.ticker}",
            "",
            "**Flow Details:**",
            f"• Premium: ${signal.premium/1000:.0f}K ({signal.size:,} contracts)",
            f"• Side: {signal.side} ({'BUYING' if signal.side == 'ASK' else 'SELLING'})",
            f"• Strike: ${signal.strike:.2f} {signal.direction.upper()} ({strike_status}, {abs(otm_pct):.0f}% {'OTM' if otm_pct > 0 else 'ITM'})",
            f"• DTE: {signal.dte}d",
            f"• Stock: ${signal.stock_price:.2f}",
            ""
        ]

        # Add Momo data if available
        if momo_data:
            alert_parts.extend([
                "**Momo Pro:**",
                f"• Vector: {momo_data.get('vector', 'N/A')}",
                f"• Momentum: {momo_data.get('momentum', 'N/A')}",
                f"• Volume: {momo_data.get('volume', 'N/A')}",
                ""
            ])

        # Add catalyst if found
        if catalyst:
            alert_parts.extend([
                "**Catalyst:**",
                f"• {catalyst}",
                ""
            ])
        else:
            alert_parts.append("**Catalyst:** ✅ No news (organic move)\n")

        # Add recommendation
        expiry_date = datetime.now()
        from datetime import timedelta
        expiry_date += timedelta(days=signal.dte)

        alert_parts.extend([
            f"**Trade Type:** {trade_type} ({signal.dte} days)",
            f"**Recommendation:** {signal.ticker} {expiry_date.strftime('%b %d')} ${signal.strike:.0f} {signal.direction.upper()}",
            "",
            f"**Confidence:** {confidence}/10",
            ""
        ])

        message = "\n".join(alert_parts)

        # Send to Discord
        async with self.discord:
            await self.discord.send_message(message)

        logger.info(f"Sent flow alert for {signal.ticker}")

    async def check_flow(self, flow_data: Dict) -> Optional[FlowSignal]:
        """
        Check if a flow meets alert criteria

        Args:
            flow_data: Dict with keys: ticker, premium, side, strike, dte,
                      stock_price, size, direction

        Returns:
            FlowSignal if meets criteria, None otherwise
        """
        # Create unique ID for this flow
        flow_id = (
            f"{flow_data['ticker']}_"
            f"{flow_data['strike']}_"
            f"{flow_data['direction']}_"
            f"{flow_data['dte']}"
        )

        # Skip if we've already alerted on this
        if flow_id in self.seen_flows:
            return None

        # Check premium threshold
        if flow_data['premium'] < self.min_premium:
            return None

        # Check if buying (ASK side = more significant)
        if flow_data['side'] != 'ASK':
            logger.debug(f"Skipping {flow_data['ticker']} - not ASK side")
            return None

        # Create signal
        signal = FlowSignal(**flow_data)

        # Mark as seen
        self.seen_flows.add(flow_id)

        return signal

    def calculate_confidence(
        self,
        signal: FlowSignal,
        has_catalyst: bool,
        momo_data: Optional[Dict] = None
    ) -> int:
        """Calculate confidence score 1-10"""
        confidence = 5  # Base

        # Premium size
        if signal.premium >= 500000:  # $500K+
            confidence += 2
        elif signal.premium >= 200000:  # $200K+
            confidence += 1

        # Catalyst
        if has_catalyst:
            confidence += 1

        # Momo confirmation
        if momo_data:
            vector = momo_data.get('vector', 0)
            if vector >= 9:
                confidence += 2
            elif vector >= 8:
                confidence += 1

        # DTE sweet spot (20-45 days)
        if 20 <= signal.dte <= 45:
            confidence += 1

        return min(confidence, 10)


async def main():
    """Test function"""
    from config_loader import load_config

    config = load_config('config.yaml')
    discord = DiscordNotifier(config['discord']['webhook_url'])

    monitor = MomoUWMonitor(discord)

    # Test signal
    test_flow = {
        'ticker': 'USAS',
        'premium': 500000,
        'side': 'ASK',
        'strike': 15.0,
        'dte': 51,
        'stock_price': 9.33,
        'size': 10000,
        'direction': 'call'
    }

    signal = await monitor.check_flow(test_flow)
    if signal:
        confidence = monitor.calculate_confidence(
            signal,
            has_catalyst=True,
            momo_data=None
        )

        await monitor.send_flow_alert(
            signal,
            catalyst="Jan 8 - Announced advancements at newly acquired Crescent Silver Mine",
            confidence=confidence
        )


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
