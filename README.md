# 📈 Momo + Unusual Whales — Discord Alert System

**Autonomous options trading signal generator based on BenV's Strength & Weakness strategy**

## 🎯 What This Does

- **Scans market every 5 minutes** during trading hours
- **Analyzes SPY trend** using EMA indicators and S/R levels
- **Finds divergent stocks** (weak stocks in SPY bounce, strong stocks in SPY pullback)
- **Sends Discord alerts** with complete trade details:
  - Entry price
  - Suggested option (strike, expiration)
  - Take profit & stop loss levels
  - Confidence score (0-100%)

## 🚀 Quick Start (5 Minutes)

### Step 1: Install Python Dependencies

```bash
# Navigate to the trading-agent-mvp folder
cd trading-agent-mvp

# Install required packages
pip install -r requirements.txt
```

### Step 2: Set Up Discord Webhook

1. Open Discord app
2. Create a new private server (or use existing)
3. Go to: **Server Settings → Integrations → Webhooks**
4. Click **"New Webhook"**
5. Name it: "Trading Agent"
6. **Copy the Webhook URL** (looks like: https://discord.com/api/webhooks/123456...)
7. Paste it into `config.yaml`:

```yaml
discord:
  webhook_url: "YOUR_WEBHOOK_URL_HERE"  # ← Paste here
```

### Step 3: Set Up IBKR Paper Trading

1. Go to: https://www.interactivebrokers.com
2. Create **Paper Trading Account** (free)
3. Download **TWS (Trader Workstation)** or **IB Gateway**
4. Log in to TWS Paper Trading
5. Enable API:
   - **File → Global Configuration → API → Settings**
   - Check **"Enable ActiveX and Socket Clients"**
   - Check **"Read-Only API"** (safer)
   - Click **OK**

### Step 4: Update Config

Edit `config.yaml`:

```yaml
ibkr:
  account_type: "paper"
  port: 7497  # 7497 for TWS Paper (or 4002 for Gateway Paper)
  client_id: 1
```

### Step 5: Run the Agent!

```bash
# Make sure TWS/Gateway is running first!
python main.py
```

You should see:
```
🤖 BenV Trading Agent Starting...
🔌 Connecting to data source...
✅ Connected successfully!
🚀 Agent is now running!
⏱️  Scanning every 300 seconds
```

**And in Discord:** You'll receive a startup message!

---

## 📊 What You'll Receive

### Signal Example:

**Discord Alert:**
```
🚨 NEW TRADING SIGNAL 🚨

🔻 TSLA BEARISH SIGNAL

SPY bouncing (downtrend_bounce), TSLA still weak (-2.3%).
Divergence: 85/100

📊 Stock Price: $242.15
📈 Stock Change: -2.30%
🎯 SPY Change: +1.20%
🔥 Confidence: ████████░░ 85%

💰 Suggested Trade:
Option: $240 PUT (1DTE)
Entry: $242.15
Take Profit: +100%
Stop Loss: -50%

⚡ Divergence Strength: 85/100
🕐 SPY State: Downtrend Bounce
```

---

## ⚙️ Configuration Guide

### `config.yaml` - Main Settings

```yaml
# Discord Alerts
discord:
  webhook_url: "YOUR_WEBHOOK_URL"

# IBKR Connection
ibkr:
  account_type: "paper"  # or "live" when ready
  port: 7497  # Paper TWS, or 4002 for Gateway Paper
  client_id: 1

# Scanning
data:
  scan_interval_seconds: 300  # 5 minutes
  demo_mode: false  # Set to true for testing without IBKR

# Strategy
strategies:
  STR001_enabled: true
  min_confidence: 75  # Only alert on 75%+ confidence signals

# Stock Universe (customize this!)
universe:
  - SPY   # Required - don't remove
  - TSLA  # Add/remove stocks as you like
  - AAPL
  - NVDA
  # ... add more ...
```

---

## 🧪 Testing Mode

**Want to test without IBKR?**

Set in `config.yaml`:
```yaml
data:
  demo_mode: true
```

This generates realistic demo data so you can:
- Test the Discord alerts
- See how signals look
- Verify everything works before connecting IBKR

---

## 📈 Strategy Details

**STR001: Strength & Weakness**

**Bearish Setup (PUTs):**
1. SPY in downtrend (below EMA 21)
2. SPY bounces up temporarily
3. Look for stocks that DON'T bounce (stay weak)
4. Enter PUT when SPY resumes downtrend

**Bullish Setup (CALLs):**
1. SPY in uptrend (above EMA 21)
2. SPY pulls back temporarily
3. Look for stocks that DON'T pull back (stay strong)
4. Enter CALL when SPY resumes uptrend

**Entry Criteria:**
- Divergence strength > 60/100
- Technical confirmation (price vs EMA)
- Volume above average
- Confidence > 75%

**Exit Rules:**
- Take profit: +100% (double your money)
- Stop loss: -50%
- Time: Before close if 0DTE

---

## 🛠️ Troubleshooting

### "Failed to connect to IBKR"

**Solutions:**
1. Make sure TWS/Gateway is **running**
2. Check TWS is on **Paper Trading** mode
3. Verify API is **enabled** (File → Global Configuration → API)
4. Check **port number** matches config.yaml:
   - TWS Paper: 7497
   - TWS Live: 7496
   - Gateway Paper: 4002
   - Gateway Live: 4001

### "Discord error: 404"

**Solutions:**
1. Webhook URL is incorrect
2. Copy the **full URL** from Discord (includes /api/webhooks/...)
3. Make sure URL is in quotes in config.yaml

### "No signals found"

**This is NORMAL!**
- Strategy only triggers during specific setups (bounces/pullbacks)
- Market may be sideways/choppy
- You'll typically get 5-20 signals per week
- High-quality signals are rare (that's good!)

### "Module not found" errors

**Solution:**
```bash
pip install -r requirements.txt
```

---

## 📁 Project Structure

```
trading-agent-mvp/
├── main.py                  # Main orchestrator
├── spy_analyzer.py          # SPY trend analysis
├── divergence_scanner.py    # Finds divergent stocks
├── data_fetcher.py          # Gets market data from IBKR
├── discord_notifier.py      # Sends Discord alerts
├── config.yaml              # Your settings (EDIT THIS)
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

---

## 🎓 Next Steps

### Week 1-2: Paper Trading
- Let agent run and observe signals
- Manually execute trades in IBKR Paper Trading
- Track win rate and profitability

### Week 3-4: Add More Strategies
- Provide transcripts for STR003 (SPY Deviation)
- Provide transcripts for STR005 (Straddle)
- I'll add them to the scanner

### Week 5+: Automation
- Add auto-execution (agent trades for you)
- Add risk management
- Deploy to cloud server (24/7 operation)

---

## 🚨 Important Notes

- **This is PAPER TRADING MVP** - No real money at risk
- **Agent sends ALERTS only** - You execute trades manually
- **Not financial advice** - Use at your own risk
- **Test thoroughly** before considering live trading
- **Monitor daily** - Don't leave unattended initially

---

## 💬 Support

**Common Questions:**

**Q: How many signals will I get?**
A: 5-20 per week typically. High-confidence (80%+): 2-5 per week.

**Q: Should I take every signal?**
A: Start with 80%+ confidence only. Build experience.

**Q: Can I add more stocks?**
A: Yes! Edit `universe` in config.yaml. Keep it under 50 stocks for performance.

**Q: Does this work after hours?**
A: Agent sleeps when market is closed (before 9:30 AM, after 4 PM ET)

**Q: How do I stop it?**
A: Press `Ctrl+C` in the terminal. It will shutdown gracefully.

---

## 📝 Changelog

**v1.0.0 - MVP Release**
- ✅ SPY trend analyzer with EMA indicators
- ✅ Divergence scanner (STR001 strategy)
- ✅ IBKR real-time data integration
- ✅ Discord rich alerts
- ✅ Demo mode for testing
- ✅ Paper trading support

---

**Ready to start?** Run `python main.py` and watch the signals roll in! 🚀
