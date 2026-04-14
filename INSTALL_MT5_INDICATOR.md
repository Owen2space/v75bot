# Install MT5 Bot Visualizer - Step by Step

## What This Does

The `V75_Bot_Visualizer.mq5` indicator will show you EXACTLY what your Python bot is analyzing in real-time:

- **Blue line** = EMA 20 (fast trend)
- **Red line** = EMA 50 (slow trend)
- **Green dotted lines** = Entry zone (between EMAs)
- **Green arrows** = LONG entry signals (where bot would buy)
- **Red arrows** = SHORT entry signals (where bot would sell)
- **Info panel** = Live status showing trend, zone, RSI, and entry conditions

---

## Installation (5 minutes)

### Step 1: Copy the File

1. Locate the file `V75_Bot_Visualizer.mq5` in your bot folder
2. Copy it (Ctrl+C)

### Step 2: Open MT5 Data Folder

1. Open MetaTrader 5
2. Click **File** → **Open Data Folder**
3. Navigate to: `MQL5` → `Indicators`
4. Paste the file here (Ctrl+V)

Alternative path:
```
C:\Users\Owen\AppData\Roaming\MetaQuotes\Terminal\<YOUR_TERMINAL_ID>\MQL5\Indicators\
```

### Step 3: Compile the Indicator

1. In MT5, press **F4** (opens MetaEditor)
2. In MetaEditor, click **File** → **Open**
3. Navigate to `Indicators` folder
4. Open `V75_Bot_Visualizer.mq5`
5. Click **Compile** button (or press F7)
6. Check for "0 errors, 0 warnings" at the bottom
7. Close MetaEditor

### Step 4: Attach to Chart

1. Open V75 chart (Volatility 75 Index)
2. Set timeframe to **M15** (15 minutes)
3. In Navigator panel (Ctrl+N), expand **Indicators** → **Custom**
4. Find `V75_Bot_Visualizer`
5. Drag it onto the V75 M15 chart
6. Click **OK** in the settings dialog (default settings are correct)

---

## What You'll See

### Chart Elements:

1. **EMA Lines:**
   - Blue line (EMA 20) - Fast moving average
   - Red line (EMA 50) - Slow moving average
   - When blue > red = Uptrend
   - When red > blue = Downtrend

2. **Entry Zone:**
   - Green dotted lines between the two EMAs
   - This is where price should pull back to before entry
   - Bot waits for price to enter this zone, then break out

3. **Signal Arrows:**
   - **Green arrow UP** = LONG signal (bot would buy here)
   - **Red arrow DOWN** = SHORT signal (bot would sell here)
   - These appear ONLY when ALL conditions are met

4. **Info Panel (Top-Left):**
   ```
   === V75 BOT STATUS ===
   Trend: UPTREND (or DOWNTREND or NONE)
   Status: IN LONG ZONE (or Outside Zone)
   RSI: 54.3
   EMA20: 12345.67
   EMA50: 12340.12
   ATR: 45.23
   
   Entry Conditions:
   Long Trend: ✓
   Long Zone: ✗
   Short Trend: ✗
   Short Zone: ✗
   ```

---

## How to Use It

### Watching for Trades:

1. **Check Trend** - Info panel shows current trend direction
2. **Wait for Zone** - Status changes to "IN LONG ZONE" or "IN SHORT ZONE"
3. **Watch for Arrow** - When all conditions align, arrow appears
4. **Bot trades** - Your Python bot will execute within 60 seconds

### Understanding the Signals:

**LONG Signal (Green Arrow):**
- Trend is UP (blue EMA above red EMA)
- Price pulled back INTO the zone (between EMAs)
- Price closed ABOVE blue EMA (breakout)
- RSI reclaimed above 52
- All checkmarks green in info panel

**SHORT Signal (Red Arrow):**
- Trend is DOWN (red EMA above blue EMA)
- Price pulled back INTO the zone
- Price closed BELOW blue EMA
- RSI dropped below 48
- All checkmarks green in info panel

---

## Troubleshooting

### "I don't see the indicator in Navigator"
- Close and reopen MT5
- Make sure you compiled it (F4 → F7)
- Check it's in the correct folder: `MQL5/Indicators/`

### "Compilation errors"
- Make sure you copied the ENTIRE file
- Check for any missing characters
- Try copying again from the original file

### "Indicator attached but nothing shows"
- Make sure you're on M15 timeframe
- Wait for a few candles to form (needs 50+ bars)
- Check indicator is enabled (right-click chart → Indicators List)

### "I see arrows but bot didn't trade"
- Bot checks additional conditions (spread, ATR limits, H1 trend)
- Bot might have already hit max trades for the day (3)
- Bot might have an open position already
- Check bot logs for the exact reason

### "Info panel is in the way"
- Right-click indicator → Properties
- Change `ShowInfo` to `false` to hide panel
- Or drag the chart to see around it

---

## Customization (Optional)

Right-click the indicator → Properties → Inputs:

- `ShowSignals` = Show/hide entry arrows
- `ShowZone` = Show/hide entry zone lines
- `ShowInfo` = Show/hide info panel
- `RSI_Long_Min` = Minimum RSI for long (default 52)
- `RSI_Short_Max` = Maximum RSI for short (default 48)

Don't change these unless you also change your bot's config!

---

## Comparing with Bot

To verify the indicator matches your bot:

1. **Check config file:** `config/config_v75_only.yaml`
2. **Compare settings:**
   - EMA periods: 20 and 50 ✓
   - RSI period: 14 ✓
   - ATR period: 14 ✓
   - RSI thresholds: 52 (long), 48 (short) ✓

If you change the bot's config, update the indicator settings to match.

---

## What to Expect

Based on backtest (670 trades over 1 year):

- **Arrows are RARE** - You might see 1-2 per day
- **Long gaps are normal** - Can go 12-24 hours without signal
- **Most setups fail** - Bot rejects 65% of potential trades
- **When arrow appears** - Bot should trade within 1 minute

The indicator shows you WHY the bot isn't trading:
- Trend not aligned? → Wait for EMAs to separate
- Not in zone? → Wait for pullback
- RSI not confirming? → Wait for momentum shift

---

## Pro Tips

1. **Multi-timeframe:** Open H1 chart alongside M15 to see bigger trend
2. **Zoom out:** Look at last 50-100 candles to see pattern
3. **Be patient:** Arrows are rare because strategy is selective
4. **Trust the system:** If no arrow, bot is correct to wait

---

## Summary

This indicator is a window into your bot's brain. When you see a green or red arrow, that's exactly where your bot would enter a trade. The info panel shows you in real-time what conditions are met and what's missing.

Install it, watch it for a few hours, and you'll understand why your bot is being so selective. The 10-hour wait without trades makes perfect sense when you see the chart conditions.

Good luck! 🚀
