"""
Quick script to send Momo/UW flow alert via existing Discord notifier
"""

import asyncio
import sys
from pathlib import Path
import yaml

# Add parent directory to path to import discord_notifier
sys.path.insert(0, str(Path(__file__).parent))

from discord_notifier import DiscordNotifier


async def send_mu_alert():
    """Send MU PUT alert to Discord"""

    # Load webhook from config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)

    webhook_url = config['discord']['webhook_url']
    notifier = DiscordNotifier(webhook_url)

    # Build MU alert embed
    embed = {
        'title': '🚨 BEARISH SEMICONDUCTOR ALERT - MU',
        'description': '**Micron Technology (MU) - MASSIVE PUT ACCUMULATION**\n\nInstitutional bearish positioning detected via Unusual Whales + Momo Pro monitoring',
        'color': 0xFF4444,  # Red for bearish
        'fields': [
            {
                'name': '📊 Flow Details',
                'value': (
                    '**Premium:** $200K+ total institutional flow\n'
                    '**Strike:** $370 PUT\n'
                    '**DTE:** 9 days (expires Feb 6)\n'
                    '**Current Price:** $429.20\n'
                    '**% OTM:** 14%'
                ),
                'inline': False
            },
            {
                'name': '🎯 Trade Classification',
                'value': '**SWING** (7-12 day hold)',
                'inline': True
            },
            {
                'name': '🔥 Confidence',
                'value': '**7.5/10**',
                'inline': True
            },
            {
                'name': '📉 Direction',
                'value': '**BEARISH PUTs**\nLarge institutional bearish positioning',
                'inline': True
            },
            {
                'name': '🔍 Catalysts',
                'value': (
                    '• **Microsoft Maia 200 AI chip** (announced Jan 26) - AMD dropped 3.3% on this news\n'
                    '• **MU at all-time highs** - Stock hit $412 on Jan 23, up 9.49% last week\n'
                    '• **ASML bearish sector outlook** - Conservative guidance, declining China revenue\n'
                    '• **Profit-taking setup** - Institutions betting on pullback BEFORE next earnings cycle'
                ),
                'inline': False
            },
            {
                'name': '⚠️ Momo Pro Cross-Reference',
                'value': (
                    '**MU NOT showing weakness in Momo Stream yet** = Flow is AHEAD of price action\n'
                    'This is early institutional positioning. No red signals yet.\n\n'
                    '**Secondary signal:** NVDA also seeing $56K PUT accumulation (12d DTE)'
                ),
                'inline': False
            },
            {
                'name': '📝 Flow Pattern',
                'value': (
                    'Multiple sweeps all targeting **same strike/expiry ($370, Feb 6)**:\n'
                    '• $82K (largest single sweep)\n'
                    '• $31K, $20K, $14K, $13K, $13K, $12K, $11K\n'
                    '• Plus many smaller sweeps ($6-10K each)\n'
                    '• ALL tagged BEARISH on Unusual Whales'
                ),
                'inline': False
            },
            {
                'name': '💡 Key Notes',
                'value': (
                    '• PUT flow this size is rare - institutions are positioning\n'
                    '• Shorter dated (9d) vs USAS (51d) = more immediate play\n'
                    '• Clear catalyst (Microsoft in-house chips = sector headwind)\n'
                    '• Stock at ATH = prime profit-taking target\n'
                    '• Expires BEFORE next earnings = pure technical/momentum play'
                ),
                'inline': False
            }
        ],
        'footer': {
            'text': 'Momo Pro + Unusual Whales Live Monitor'
        },
        'timestamp': '2026-01-28T17:01:20Z'  # Time of flow detection
    }

    # Send to Discord
    async with notifier:
        await notifier.send_message(
            content='🚨 **MOMO/UW FLOW ALERT** 🚨',
            embeds=[embed]
        )

    print("✅ MU alert sent to Discord!")


if __name__ == "__main__":
    asyncio.run(send_mu_alert())
