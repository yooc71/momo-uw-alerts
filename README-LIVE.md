# Trading Agent - LIVE Version

## ✅ This is Your Active Trading Agent

This folder is in a location I can access and update for you.

**No more Desktop files!** Run everything from here now.

---

## 🚀 How to Start the Agent

**Double-click this file:**
```
START-AGENT.command
```

That's it! The agent will:
- Connect to IBKR (make sure TWS is running first)
- Start monitoring Space & Minerals stocks
- Send Discord alerts when it finds trading signals

---

## 📊 Current Configuration

### Stocks Being Monitored (Space & Minerals):
**Space/Aerospace:**
- RKLB (Rocket Lab)
- ASTS (AST SpaceMobile)
- LUNR (Intuitive Machines)
- SATL (Satellogic)
- SPIR (Spire Global)

**Minerals/Mining:**
- RDW (Redwire)
- SIDU (Sidus Space)
- TMC (The Metals Company)
- MP (MP Materials)
- IE (Ivanhoe Electric)

### Settings:
- **Market Hours:** 9:30 AM - 4:00 PM ET (4:30 PM - 11:00 PM Israel time)
- **Scan Interval:** Every 5 minutes during market hours
- **Min Confidence:** 75% (only high-quality signals)
- **Logging:** DEBUG mode (shows why stocks pass/fail)
- **Discord:** Enabled (you'll get alerts)
- **IBKR:** Real-time data from TWS Paper Trading

---

## 🔍 What You'll See in DEBUG Mode

The agent now shows detailed analysis for each stock:

```
🔎 Scanning for divergent stocks...

   RKLB: Divergence=85, Stock=-9.5%, SPY=+1.2%
      ✅ SIGNAL! Confidence=87% (SPY:80 + Tech:15 + Div:25)

   LUNR: Divergence=55, Stock=-8.0%, SPY=+1.2%
      ❌ Rejected: Divergence 55 < 60

   SIDU: Divergence=92, Stock=-18.5%, SPY=+1.2%
      ✅ SIGNAL! Confidence=93% (SPY:80 + Tech:20 + Div:27)
```

**What this means:**
- **Divergence score:** How differently the stock is moving vs SPY
- **Stock %:** Stock's price movement
- **SPY %:** SPY's price movement
- **Confidence breakdown:** Shows exactly why signal met the threshold

---

## 📱 Discord Alerts

You'll receive TWO types of alerts:

### 1. SPY Market Analysis
When SPY enters a tradeable setup (downtrend bounce or uptrend pullback)

### 2. Stock Trading Signals
When individual stocks show strong divergence:
- **Symbol & Price**
- **Direction** (PUT or CALL)
- **Confidence %**
- **Option recommendations** (strike, expiry)
- **Risk/Reward** (stop loss, take profit levels)

---

## ⚙️ How I Can Help

Since this folder is in a location I can access:

**I can update things for you:**
- Change stock list
- Adjust confidence thresholds
- Modify scan intervals
- Add new features
- Fix bugs

**Just tell me what you want changed and I can do it directly!**

---

## 🛑 To Stop the Agent

Press **Control + C** in the Terminal window

---

## 📋 Before Each Trading Session

1. **Open TWS** (Trader Workstation)
2. **Log into Paper Trading**
3. **Verify API is enabled:**
   - File → Global Configuration → API → Settings
   - Enable ActiveX and Socket Clients
   - Port: 7497
   - Add 127.0.0.1 to trusted IPs
4. **Double-click START-AGENT.command**
5. **Watch for Discord alerts!**

---

## 🐛 Troubleshooting

**"Failed to connect to IBKR"**
- Make sure TWS is running
- Check that you're logged into Paper Trading (not Live)
- Verify API settings in TWS

**"Market is closed"**
- Agent sleeps outside 9:30 AM - 4:00 PM ET
- Check current time: should be 4:30 PM - 11:00 PM Israel time

**"No signals found"**
- This is normal! Agent is being selective
- Needs SPY to be in a setup (downtrend bounce or uptrend pullback)
- Needs stocks to show strong divergence (60+ score)
- With DEBUG mode, you'll see exactly why stocks are rejected

**Not receiving Discord alerts**
- Check that webhook URL is correct in config.yaml
- Test with: `python3 test-discord.py`

---

## 📁 Important Files

- `START-AGENT.command` - Click to start (use this one!)
- `config.yaml` - All settings
- `main.py` - Main orchestrator
- `spy_analyzer.py` - Analyzes SPY for setups
- `divergence_scanner.py` - Finds divergent stocks
- `discord_notifier.py` - Sends alerts
- `logs/trading_agent.log` - Full detailed logs

---

## 🎯 Strategy: BenV STR001 (Strength & Weakness)

**Bearish Setup (PUT options):**
1. SPY in downtrend but temporarily bouncing up
2. Find stocks that DON'T bounce, continue down
3. These are weak stocks showing relative weakness
4. Enter PUT options

**Bullish Setup (CALL options):**
1. SPY in uptrend but temporarily pulling back
2. Find stocks that DON'T pull back, continue up
3. These are strong stocks showing relative strength
4. Enter CALL options

---

Last Updated: January 27, 2026
Location: /sessions/amazing-eloquent-turing/mnt/outputs/trading-agent-live/
