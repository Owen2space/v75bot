# Install Strategy Zones Indicator

This indicator shows EXACTLY where the bot is looking for trades on your MT5 chart.

## What It Shows

### Visual Elements
1. **Blue Line (EMA20)** - Fast moving average
2. **Red Line (EMA50)** - Slow moving average
3. **Green Dotted Zone** - LONG entry zone (when in uptrend)
4. **Red Dotted Zone** - SHORT entry zone (when in downtrend)
5. **Status Text** - Current market condition and what bot is waiting for

### How to Read It

#### UPTREND (EMA20 > EMA50, RSI > 52)
- Green zone appears between the EMAs
- Bot waits for price to pull back INTO the green zone
- Then waits for candle to close ABOVE EMA20
- **That's when it enters LONG**

#### DOWNTREND (EMA20 < EMA50, RSI < 48)
- Red zone appears between the EMAs
- Bot waits for price to pull back INTO the red zone
- Then waits for candle to close BELOW EMA20
- **That's when it enters SHORT**

#### NO TREND
- No zones shown
- Bot waits for clear trend to develop

## Installation Steps

### 1. Copy the Indicator File
```bash
# The file is already in your project folder:
V75_Bot_Strategy_Zones.mq5
```

### 2. Install in MT5

**Option A: Via File Explorer**
1. Open File Explorer
2. Navigate to: `C:\Users\Owen\AppData\Roaming\MetaQuotes\Terminal\<YOUR_MT5_ID>\MQL5\Indicators\`
3. Copy `V75_Bot_Strategy_Zones.mq5` to this folder
4. In MT5, go to Navigator → Indicators → right-click → Refresh

**Option B: Via MT5 MetaEditor**
1. In MT5, press F4 (opens MetaEditor)
2. File → Open Data Folder
3. Navigate to `MQL5\Indicators\`
4. Copy `V75_Bot_Strategy_Zones.mq5` here
5. In MetaEditor, File → Open → select the file
6. Click "Compile" button (or F7)
7. Should say "0 errors, 0 warnings"

### 3. Add to Chart
1. In MT5, open V75 chart (M5 or M15 timeframe)
2. Navigator → Indicators → Custom → V75_Bot_Strategy_Zones
3. Double-click or drag to chart
4. Click OK (default settings are correct)

### 4. What You'll See

The indicator will show:
- **Top left corner**: Current market status
  - "UPTREND - Wait for pullback to GREEN zone"
  - "DOWNTREND - Wait for pullback to RED zone"
  - "IN LONG ZONE - Waiting for close above EMA20"
  - "IN SHORT ZONE - Waiting for close below EMA20"
  - "NO CLEAR TREND - Bot waiting"

- **RSI value**: Shows current RSI and thresholds

- **Colored zones**: Shows where bot is looking for entries

## Current Market Example (March 7, 2026)

Based on the analysis we just ran:

```
Price: 33,105
EMA20: 33,436 (blue line)
EMA50: 33,597 (red line)
RSI: 23

Status: "DOWNTREND - Wait for pullback to RED zone"

What's happening:
- Price is WAY below the red zone (overextended)
- Bot is waiting for price to bounce UP to 33,400-33,600
- When price enters red zone and closes below EMA20
- Bot will enter SHORT
```

## Troubleshooting

### Indicator not showing
- Make sure you compiled it (F7 in MetaEditor)
- Check for errors in compilation
- Refresh Navigator (right-click → Refresh)

### Lines not appearing
- Make sure you're on V75 chart
- Check that timeframe has enough bars (need 50+)
- Try removing and re-adding indicator

### Wrong timeframe
- The indicator works on ANY timeframe
- But bot uses M15 for trend and M5 for entry
- Best to add it to BOTH M15 and M5 charts

## Using With the Bot

### Recommended Setup
1. **M15 Chart** - Add indicator to see TREND direction
2. **M5 Chart** - Add indicator to see ENTRY zones
3. Keep both charts open side-by-side

### What to Watch For
1. M15 shows clear trend (green or red zone appears)
2. Price pulls back into the zone on M5
3. Candle closes in direction of trend
4. **Bot takes the trade**

### Why Bot Might Not Trade Even in Zone
The indicator shows the MAIN conditions, but bot also checks:
- RSI reclaim (RSI bounced from oversold/overbought)
- EMA slope (EMAs moving in trend direction)
- Volume surge (if available)
- Minimum confidence score (3+ rules passed)

The indicator shows you 80% of the logic - the bot has additional filters for quality.

## Summary

This indicator lets you SEE what the bot is thinking:
- Where it's looking for trades (colored zones)
- What market condition it sees (status text)
- Why it's waiting (RSI values, trend status)

You can now watch the market and understand exactly when the bot will trade!
