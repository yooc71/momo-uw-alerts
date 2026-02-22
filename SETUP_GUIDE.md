# 📖 Complete Setup Guide - BenV Trading Agent

**Follow these steps in order. Total time: ~20 minutes**

---

## ✅ Prerequisites Checklist

Before you begin, you need:

- [ ] **Mac computer** (you have this!)
- [ ] **Internet connection**
- [ ] **Discord account** (free)
- [ ] **Interactive Brokers Paper Trading account** (free)
- [ ] **30 minutes of time**

---

## 📝 Step-by-Step Setup

### STEP 1: Install Python (5 minutes)

**Open Terminal:**
1. Press `Command + Space`
2. Type "Terminal"
3. Press Enter

**Install Homebrew (if not installed):**
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

**Install Python 3.11:**
```bash
brew install python@3.11
```

**Verify installation:**
```bash
python3.11 --version
```
Should show: `Python 3.11.x`

---

### STEP 2: Download Trading Agent (2 minutes)

1. Download the `trading-agent-mvp.zip` file
2. Double-click to extract it
3. You should see a folder called `trading-agent-mvp`
4. Remember where it is (e.g., Downloads folder)

**Open Terminal in the folder:**
```bash
cd ~/Downloads/trading-agent-mvp
```
(Adjust path if you put it somewhere else)

---

### STEP 3: Install Python Packages (3 minutes)

**In Terminal:**
```bash
# Create virtual environment
python3.11 -m venv venv

# Activate it
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

**You should see:**
```
Successfully installed ib-insync pandas numpy discord.py ...
```

**✅ Python setup complete!**

---

### STEP 4: Set Up Discord Webhook (2 minutes)

**Create Discord Server:**
1. Open Discord app or web (discord.com)
2. Click the `+` icon on left sidebar
3. Select "Create My Own"
4. Select "For me and my friends"
5. Name it: "Trading Signals"
6. Click "Create"

**Create Webhook:**
1. Click gear icon next to "Trading Signals" (Server Settings)
2. Click "Integrations" on the left
3. Click "Webhooks"
4. Click "New Webhook"
5. Name it: "BenV Trading Agent"
6. Select channel: #general
7. Click "Copy Webhook URL"

**Paste into config:**
1. Open `config.yaml` in a text editor
2. Find the line:
   ```yaml
   webhook_url: "YOUR_DISCORD_WEBHOOK_URL_HERE"
   ```
3. Replace with your webhook URL:
   ```yaml
   webhook_url: "https://discord.com/api/webhooks/1234567890/abcdefg..."
   ```
4. Save the file

**✅ Discord setup complete!**

---

### STEP 5: Set Up IBKR Paper Trading (5 minutes)

**Create Paper Trading Account:**
1. Go to: https://www.interactivebrokers.com
2. Click "Open Account"
3. Select "Individual"
4. Fill in your information
5. For "Trading Experience": You can enter "Limited" (it's paper trading)
6. Complete registration
7. You'll receive login credentials via email

**Download TWS (Trader Workstation):**
1. Go to: https://www.interactivebrokers.com/en/trading/tws.php
2. Download "TWS for Mac"
3. Install the application
4. Open TWS

**Enable API Access:**
1. Log in to TWS with your **Paper Trading** credentials
2. Go to: **File → Global Configuration**
3. Click **API** on the left
4. Click **Settings**
5. Check these boxes:
   - ☑️ "Enable ActiveX and Socket Clients"
   - ☑️ "Read-Only API" (recommended for safety)
   - ☑️ "Download open orders on connection"
6. **Trusted IP Addresses:** Should show `127.0.0.1` (localhost)
7. Click **OK**
8. Click **OK** again to save

**Verify TWS is running:**
- You should see the TWS main window
- Top-right should say "**Paper Trading**" (very important!)

**✅ IBKR setup complete!**

---

### STEP 6: Configure the Agent (2 minutes)

**Open `config.yaml` in text editor**

**Verify these settings:**

```yaml
discord:
  webhook_url: "https://discord.com/api/webhooks/YOUR_URL_HERE"  # ← Your webhook

ibkr:
  account_type: "paper"  # ← Make sure this says "paper"
  port: 7497  # ← 7497 for TWS Paper Trading
  client_id: 1

data:
  scan_interval_seconds: 300  # Scan every 5 minutes
  demo_mode: false  # Set to true if testing without IBKR

strategies:
  STR001_enabled: true
  min_confidence: 75  # Only 75%+ confidence signals

universe:
  - SPY   # Don't remove this!
  - TSLA
  - AAPL
  - NVDA
  - MSFT
  - META
  - GOOGL
  - AMZN
  - AMD
  - NFLX
  # Add more stocks if you want (keep under 50 total)
```

**Save the file**

**✅ Configuration complete!**

---

### STEP 7: Test the Agent (2 minutes)

**Make sure TWS is running!**

**In Terminal:**
```bash
# Activate virtual environment (if not already)
source venv/bin/activate

# Run the agent
python main.py
```

**You should see:**
```
====================================================================
🤖 BenV Trading Agent Starting...
====================================================================
🔌 Connecting to data source...
✅ Connected successfully!
🚀 Agent is now running!
⏱️  Scanning every 300 seconds
📊 Monitoring 10 symbols
🎯 Strategy: STR001 (Strength & Weakness)
====================================================================

🔍 SCAN #1 | 10:35:42
====================================================================
📊 Fetching data for 10 symbols...
✅ Received data for 10 symbols
📈 Analyzing SPY trend...
   Price: $478.32
   Trend: uptrend
   Confidence: 72%
⏸️  No setup - SPY in uptrend
   Waiting for bounce/pullback opportunity...

⏳ Next scan in 300 seconds...
```

**Check Discord:**
- You should see a message: "🤖 Trading Agent Started"

**✅ Agent is working!**

---

## 🎉 Congratulations!

Your trading agent is now:
- ✅ Connected to IBKR
- ✅ Monitoring SPY and 10 stocks
- ✅ Scanning every 5 minutes
- ✅ Sending alerts to Discord

---

## 📊 What Happens Next?

### During Market Hours (9:30 AM - 4:00 PM ET):
- Agent scans every 5 minutes
- When it finds a setup (SPY bounce/pullback), it analyzes all stocks
- If it finds divergent stocks, it sends Discord alerts
- You receive trade recommendations with:
  - Entry price
  - Option strike & expiration
  - Take profit & stop loss
  - Confidence score

### After Market Close:
- Agent goes to sleep
- Wakes up when market opens next day

---

## 🧪 Testing Without IBKR (Optional)

**Want to test without IBKR?**

1. Open `config.yaml`
2. Change:
   ```yaml
   data:
     demo_mode: true  # ← Change to true
   ```
3. Run: `python main.py`
4. Agent will use demo data instead of IBKR
5. You'll still receive Discord alerts with realistic signals

**When ready for real data, change back to `false`**

---

## 📱 Monitoring Your Agent

### See Live Output:
- Keep Terminal window open
- Watch for scans every 5 minutes
- You'll see when signals are found

### Get Mobile Alerts:
- Install Discord app on your phone
- Join your "Trading Signals" server
- Get push notifications for every signal!

---

## 🛑 Stopping the Agent

**To stop gracefully:**
1. Go to Terminal window
2. Press `Ctrl + C`
3. Agent will shutdown cleanly
4. It will send a daily summary to Discord

---

## 🔄 Running It Again

**Next time you want to run the agent:**

```bash
# 1. Make sure TWS is running
# 2. Open Terminal
cd ~/Downloads/trading-agent-mvp
source venv/bin/activate
python main.py
```

**That's it!**

---

## ❓ Troubleshooting

### "Failed to connect to IBKR"

**Check:**
1. Is TWS running?
2. Is it in Paper Trading mode? (top-right corner)
3. Is API enabled? (File → Global Configuration → API)
4. Is port 7497 in config.yaml?

**Fix:**
- Restart TWS
- Re-enable API settings
- Make sure firewall isn't blocking

### "Discord error 404"

**Check:**
1. Did you copy the full webhook URL?
2. Is it in quotes in config.yaml?
3. Did you delete the webhook in Discord?

**Fix:**
- Copy webhook URL again from Discord
- Paste into config.yaml
- Make sure no extra spaces

### "Module not found"

**Fix:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### "Market closed - agent sleeping"

**This is normal!**
- Market hours: 9:30 AM - 4:00 PM Eastern Time
- Agent automatically sleeps outside these hours

---

## 🎓 Learning Resources

**Understanding the Signals:**
- Read BenV strategy docs (provided separately)
- Watch first few signals without trading
- Paper trade first to build confidence

**Next Steps:**
1. Week 1-2: Observe signals, don't trade yet
2. Week 3-4: Paper trade the high-confidence signals
3. Week 5+: Decide if you want to add auto-execution

---

## 📞 Need Help?

**Common Issues:**
- IBKR connection: Make sure TWS is running and API is enabled
- No signals: Normal! Strategy is selective (5-20 signals/week)
- Discord not working: Verify webhook URL is correct

**Pro Tips:**
- Keep TWS running during market hours
- Check Discord regularly for alerts
- Start with 80%+ confidence signals only
- Track your results in a spreadsheet

---

**You're all set! Let the agent find your next trade! 🚀**
