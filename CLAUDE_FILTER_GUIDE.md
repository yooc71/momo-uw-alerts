# Claude's Momo/UW Filtering System
## Optimal Signal Detection Criteria

**Last Updated:** January 28, 2026
**Session:** Test Day 1 - Learning from USAS loss

---

## 🎯 TIER 1 SIGNALS (HIGHEST PRIORITY - AUTO ALERT)

### Unusual Whales Requirements:
- ✅ **Premium:** $100K+ (institutional conviction)
- ✅ **DTE:** 7-20 days (SWING range - not gambling, not too slow)
- ✅ **Flags:** FLOOR or SWEEP only (NOT Cross, NOT Normal)
- ✅ **Symbols:** ! or ⚠️ (unusual activity markers)
- ✅ **Direction:** Single direction only (NO ↕️ mixed signals)
- ✅ **Multi-leg:** NO (avoid ML-O, ML-S, ML-* - too complex)
- ✅ **Side:** ASK (buyers - urgency indicator)
- ✅ **Pattern:** Multiple sweeps same strike/expiry = accumulation

### Momo Pro Requirements:
- ✅ **Cross-reference:** Stock showing in Momo Stream OR Discovery
- ✅ **Vector:** 8+ for bullish flows, <2 for bearish flows
- ✅ **Direction Match:** Flow direction matches Momo momentum
  - CALL flow = Green/Up in Momo
  - PUT flow = Red/Down in Momo

### Catalyst Requirements:
- ✅ **News:** Recent catalyst (earnings, announcement, sector event)
- ✅ **Timing:** Catalyst aligns with option expiry
- ✅ **Validation:** WebSearch confirms catalyst exists

### Alert Criteria:
**IF ALL TIER 1 met → Confidence 8-10/10 → AUTO ALERT**

---

## ⚡ TIER 2 SIGNALS (MONITOR - CONDITIONAL ALERT)

### Unusual Whales Requirements:
- ✅ **Premium:** $50K-$100K (significant but not huge)
- ✅ **DTE:** 7-20 days (SWING range)
- ✅ **Flags:** FLOOR or SWEEP preferred, AUTO acceptable
- ✅ **Symbols:** ! or ⚠️ preferred (but not required)
- ✅ **Direction:** Single direction (NO mixed signals)
- ✅ **Side:** ASK preferred

### Momo Pro Requirements:
**ONE OF:**
- Stock NOT in Momo yet (flow ahead of price - early positioning like MU)
- Stock in Momo but momentum not matching flow direction yet

### Catalyst Requirements:
- ✅ **News:** Clear catalyst identified via WebSearch
- ✅ **Quality:** Strong catalyst (sector news, earnings, major announcement)

### Alert Criteria:
**IF Tier 2 met + Strong Catalyst → Confidence 6-8/10 → ALERT with caveat**

**Caveat Message:**
> "⚠️ Flow ahead of price action - no Momo confirmation yet. Early institutional positioning. Monitor for price movement confirmation before entry."

---

## 🚫 TIER 3 SIGNALS (WATCH ONLY - NO ALERT)

### Characteristics:
- Premium: $20K-$50K (smaller institutional)
- DTE: 20-45 days (longer dated - slower play)
- Flags: Any (including CROSS, NORMAL)
- No Momo cross-reference
- Weak or no catalyst

### Action:
**Log for end-of-day review, DO NOT alert**

---

## ❌ REJECT SIGNALS (FILTER OUT)

### Auto-Reject Criteria:
- ⛔ **DTE < 7 days** (too risky - gambling/SPIKE plays)
- ⛔ **DTE > 45 days** (too slow - learned from USAS 51d loss)
- ⛔ **Premium < $20K** (noise - too small)
- ⛔ **Cross trades** (direction unclear)
- ⛔ **Multi-leg trades** (ML-O, ML-S, TLFT, etc - too complex)
- ⛔ **Mixed signals** (↕️ both PUT and CALL on same ticker)
- ⛔ **No catalyst** found after WebSearch

---

## 📊 UNUSUAL WHALES SYMBOL DECODER

### Trade Type Flags (in "Flags" column):
- **SWEEP** = Aggressive multi-exchange sweep (BEST - urgency)
- **FLOOR** = Exchange floor trader (BEST - institutional conviction)
- **AUTO** = Automated order (ACCEPTABLE)
- **CROSS** = Peer-to-peer trade (REJECT - unclear direction)
- **NORMAL** = Standard order (ACCEPTABLE but less priority)

### Special Symbols (leftmost column):
- **!** = Exclamation = Notable/unusual activity (PRIORITY)
- **⚠️** = Triangle warning = Special attention needed (PRIORITY)
- **↕️** = Both arrows = Mixed PUT+CALL signals (REJECT)
- **⏱️** or **⊙** = Timing/circle indicators (research meaning)

### Multi-Leg Indicators (in "Code" column):
- **ML-O** = Multi-leg opener (REJECT - complex)
- **ML-S** = Multi-leg spread (REJECT - complex)
- **TLFT** = Time spread (REJECT - complex)
- **SL** = Single leg (ACCEPT - simple directional bet)

### Order Side (in "Side" column):
- **ASK** = Buyer paying ask price (PRIORITY - urgency/conviction)
- **BID** = Seller hitting bid price (lower priority)

---

## 🔄 MOMO PRO CROSS-REFERENCE LOGIC

### Scenario 1: Flow + Momo Match (STRONGEST)
**Example:** Stock has $100K CALL flow + showing green/up in Momo Vector 8+
- **Confidence:** 9-10/10
- **Action:** Immediate alert
- **Reason:** Both institutional money AND retail momentum aligned

### Scenario 2: Flow Ahead of Momo (EARLY POSITIONING)
**Example:** Stock has $100K PUT flow + NOT showing in Momo (like MU)
- **Confidence:** 7-8/10
- **Action:** Alert with "early positioning" caveat
- **Reason:** Institutions positioning before move happens
- **Risk:** May take time to play out, or may not happen (like USAS)

### Scenario 3: Momo Without Flow (WEAKER)
**Example:** Stock showing strong Momo Vector 9+ but NO unusual options flow
- **Confidence:** 4-5/10
- **Action:** Note but don't alert
- **Reason:** Retail momentum without institutional confirmation

### Scenario 4: Conflicting Signals (REJECT)
**Example:** CALL flow + stock showing red/down in Momo, OR PUT flow + green/up
- **Confidence:** 2-3/10
- **Action:** NO alert
- **Reason:** Disagreement between institutions and price action

---

## 📈 ALERT FORMATTING TEMPLATE

### High Confidence Alert (8-10/10):
```json
{
  "title": "🚨 [BULLISH/BEARISH] ALERT - [TICKER]",
  "description": "[Company Name] ([TICKER]) - [TYPE] ACCUMULATION",
  "color": 5635925,  // Green for bullish, 17476 for bearish
  "fields": [
    {
      "name": "📊 Flow Details",
      "value": "Premium: $[AMOUNT]\nStrike: $[STRIKE] [CALL/PUT]\nDTE: [DAYS] (expires [DATE])\nPrice: $[CURRENT]\n% OTM: [PERCENT]%"
    },
    {
      "name": "🎯 Trade Type",
      "value": "SWING ([DAYS] day hold)"
    },
    {
      "name": "🔥 Confidence",
      "value": "[SCORE]/10"
    },
    {
      "name": "🔍 Catalyst",
      "value": "[CATALYST DETAILS WITH SOURCES]"
    },
    {
      "name": "✅ Momo Confirmation",
      "value": "Vector: [SCORE]\nDirection: [GREEN/RED]\nStatus: [STRONG/WEAK]"
    },
    {
      "name": "📝 Flow Pattern",
      "value": "[SWEEP DETAILS - e.g., 'Multiple $XX sweeps same strike']"
    }
  ]
}
```

### Medium Confidence Alert (6-8/10):
Same format but add:
```
"⚠️ Important Note": "Flow ahead of price action - no Momo confirmation yet. Early institutional positioning. Monitor for price movement before entry."
```

---

## 🧪 LESSONS LEARNED (Updated After Each Session)

### Session 1 - Jan 28, 2026:

**USAS Alert - LOSS:**
- ❌ 51 DTE too far dated (became 45+ day rule)
- ❌ No Momo confirmation before alert
- ❌ 60% OTM strike was too optimistic
- ❌ Generic acquisition news, not immediate catalyst
- ✅ Large flow ($500K) was correct signal
- **Lesson:** Far-dated flows need immediate price confirmation OR very strong near-term catalyst

**MU Alert - PENDING:**
- ✅ 9 DTE (SWING range - good)
- ✅ $200K+ flow (institutional conviction)
- ✅ Multiple sweeps same strike (accumulation pattern)
- ✅ Clear catalyst (Microsoft chip news affecting sector)
- ✅ Stock at ATH (profit-taking target makes sense)
- ⚠️ No Momo confirmation (flow ahead) - correctly caveatted
- **Lesson:** This was proper Tier 2 alert with appropriate warning

**WU Alert - NOT TAKEN:**
- Flow: $387K CALL (good size)
- Catalyst: Stablecoin + earnings
- Issue: 51 DTE (too far dated after USAS learning)
- **Lesson:** Should have alerted with lower confidence since far dated

### Pattern Recognition:
- ✅ First 30-45 min after open has LARGEST flows ($100K-500K)
- ✅ After 1+ hours, flow drops to $5-50K (noise increases)
- ✅ Multiple sweeps same strike = institutional accumulation (strong)
- ✅ PUT flow is rarer than CALL flow = more notable when it appears
- ✅ Semiconductor sector moves together (NVDA, MU, AVGO, AMD correlated)

---

## 🔧 TECHNICAL IMPLEMENTATION

### File Locations:
- **Alert Queue:** `/mnt/outputs/trading-agent-live/momo_alerts_queue.json`
- **Alert Sender:** `/mnt/outputs/trading-agent-live/momo_alert_sender.py`
- **Unified Runner:** `/mnt/outputs/trading-agent-live/run_all.py`

### Alert Writing Function:
```python
def write_alert_to_queue(alert_data):
    """Add alert to queue for Discord sender"""
    queue_file = Path('momo_alerts_queue.json')

    # Load existing queue
    if queue_file.exists():
        with open(queue_file, 'r') as f:
            queue = json.load(f)
    else:
        queue = []

    # Add new alert
    queue.append(alert_data)

    # Write back
    with open(queue_file, 'w') as f:
        json.dump(queue, f, indent=2)
```

### Integration with Monitoring:
1. Monitor both UW and Momo every 10-15 seconds
2. When flow detected, check against filter criteria
3. If Tier 1 or Tier 2, research catalyst via WebSearch
4. If passes all filters, write to queue JSON
5. Alert sender picks up and sends to Discord automatically

---

## 📝 NEXT SESSION IMPROVEMENTS

### To Research:
- [ ] What do ⏱️ and ⊙ symbols mean in UW?
- [ ] How to interpret OI (Open Interest) column effectively
- [ ] Volume > OI ratio significance
- [ ] Chain Bid/Ask spread quality indicator
- [ ] Skew interpretation (currently filtering > 0.7)

### To Test:
- [ ] Lower DTE range (5-15 days instead of 7-20)?
- [ ] Premium threshold ($75K instead of $100K for Tier 1)?
- [ ] Momo Vector thresholds (currently 8+ for bullish)
- [ ] Time of day filtering (focus on first 45 min only?)

### To Build:
- [ ] Historical alert tracking (win/loss ratio)
- [ ] Automatic position sizing based on confidence
- [ ] Stop loss / take profit automation based on DTE
- [ ] Correlation scanner (if MU PUTs, check all semiconductors)

---

## ⚠️ RISK WARNINGS

**NEVER:**
- Trade based on flow alone without catalyst
- Enter far-dated options (>45 DTE) without Momo confirmation
- Chase 2-5 DTE "lottery tickets" no matter how big the flow
- Follow multi-leg strategies without understanding structure
- Ignore conflicting signals (mixed PUT/CALL on same ticker)
- Trade during low-volume periods (pre-market, lunch, last 30 min)

**ALWAYS:**
- Wait for Momo confirmation on early positioning plays
- Research catalyst before alerting
- Note if flow is ahead of price action
- Track outcomes to refine filter criteria
- Verify DTE matches catalyst timeline
- Check if stock is at support/resistance levels

---

**End of Filter Guide**
