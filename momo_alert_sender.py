"""
Momo/UW Alert Sender - Monitors queue and sends to Discord
Run this alongside your trading agent to auto-send Momo/UW alerts
"""

import asyncio
import json
import yaml
import logging
from pathlib import Path
from datetime import datetime
from discord_notifier import DiscordNotifier

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s'
)
logger = logging.getLogger(__name__)


class MomoAlertSender:
    """Monitors alert queue and sends to Discord"""

    def __init__(self, config_path: str = 'config.yaml'):
        # Load config
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Discord notifier
        webhook_url = self.config['discord']['webhook_url']
        self.discord = DiscordNotifier(webhook_url)

        # Queue file
        self.queue_file = Path('momo_alerts_queue.json')
        self.sent_ids = set()  # Track what we've already sent

    def load_queue(self):
        """Load alerts from queue file"""
        if not self.queue_file.exists():
            return []

        try:
            with open(self.queue_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading queue: {e}")
            return []

    def clear_queue(self):
        """Clear the queue after sending"""
        with open(self.queue_file, 'w') as f:
            json.dump([], f)

    async def send_alert(self, alert_data):
        """Send a single alert to Discord"""

        # Build embed from alert data
        embed = {
            'title': alert_data['title'],
            'description': alert_data['description'],
            'color': alert_data.get('color', 0x5865F2),
            'fields': alert_data.get('fields', []),
            'footer': {'text': 'Momo Pro + Unusual Whales Monitor'},
            'timestamp': alert_data.get('timestamp', datetime.utcnow().isoformat())
        }

        # Send to Discord
        async with self.discord:
            await self.discord.send_message(
                content=alert_data.get('content', '🚨 **MOMO/UW FLOW ALERT** 🚨'),
                embeds=[embed]
            )

        logger.info(f"✅ Sent alert: {alert_data['title']}")

    async def run(self):
        """Main loop - check queue every 5 seconds"""
        logger.info("🚀 Momo Alert Sender started")
        logger.info("📡 Monitoring: momo_alerts_queue.json")
        logger.info("🔔 Will auto-send alerts to Discord\n")

        while True:
            try:
                # Load queue
                alerts = self.load_queue()

                # Process new alerts
                for alert in alerts:
                    alert_id = alert.get('id', alert['title'])

                    # Skip if already sent
                    if alert_id in self.sent_ids:
                        continue

                    # Send alert
                    await self.send_alert(alert)

                    # Mark as sent
                    self.sent_ids.add(alert_id)

                # Clear queue if we sent everything
                if alerts:
                    self.clear_queue()

                # Wait before next check
                await asyncio.sleep(5)

            except KeyboardInterrupt:
                logger.info("\n👋 Shutting down...")
                break
            except Exception as e:
                logger.error(f"Error: {e}")
                await asyncio.sleep(5)


def main():
    """Entry point"""
    sender = MomoAlertSender()
    asyncio.run(sender.run())


if __name__ == "__main__":
    main()
