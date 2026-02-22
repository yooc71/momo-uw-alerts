# Easy Launch Setup for Discord Alerts

## Option 1: Double-Click Launch (Easiest!)

I've created a clickable file for you:

**File Location:**
```
~/Library/Application Support/Claude/local-agent-mode-sessions/.../outputs/trading-agent-live/start-discord-alerts.command
```

**To Use:**
1. Navigate to the `trading-agent-live` folder in Finder
2. Double-click `start-discord-alerts.command`
3. Terminal will open and start monitoring for alerts!

**To make it even easier:**
- Right-click the file → "Make Alias"
- Drag the alias to your Desktop or Dock
- Now just double-click it anytime!

---

## Option 2: Terminal Alias (For Command Line Fans)

Add this to your `~/.zshrc` file:

```bash
# Trading Agent - Discord Alert Sender
alias start-alerts='python3 "$HOME/Library/Application Support/Claude/local-agent-mode-sessions/995903eb-c4d0-4820-a606-cea99968ae2b/e4abc07b-20e0-4d9b-85ba-2cef103ff795/local_d7be2784-2ba8-45cd-84cd-8eaea4a1f6e5/outputs/trading-agent-live/momo_alert_sender.py"'
```

**To set it up:**
```bash
echo 'alias start-alerts="python3 \"$HOME/Library/Application Support/Claude/local-agent-mode-sessions/995903eb-c4d0-4820-a606-cea99968ae2b/e4abc07b-20e0-4d9b-85ba-2cef103ff795/local_d7be2784-2ba8-45cd-84cd-8eaea4a1f6e5/outputs/trading-agent-live/momo_alert_sender.py\""' >> ~/.zshrc
source ~/.zshrc
```

**To use:**
```bash
start-alerts
```

---

## Option 3: Simple Function (More Flexible)

Add this to your `~/.zshrc`:

```bash
# Trading Agent Functions
function start-alerts() {
    cd "$HOME/Library/Application Support/Claude/local-agent-mode-sessions/995903eb-c4d0-4820-a606-cea99968ae2b/e4abc07b-20e0-4d9b-85ba-2cef103ff795/local_d7be2784-2ba8-45cd-84cd-8eaea4a1f6e5/outputs/trading-agent-live"
    python3 momo_alert_sender.py
}
```

**To use:**
```bash
start-alerts
```

---

## What Each Method Does

All methods will:
- ✅ Start monitoring the alert queue
- ✅ Send Discord notifications when Claude finds high-confidence signals
- ✅ Run continuously until you press Ctrl+C
- ✅ Show you real-time status in the terminal

**Recommended:** Use Option 1 (double-click) for the easiest experience!
