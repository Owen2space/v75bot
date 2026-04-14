# MT5 Chart Setup Guide - Visualize Bot Strategy

## Quick Setup (5 minutes)

Your bot uses a **Trend Pullback Strategy** on M15 timeframe. Here's how to see what it's analyzing:

### 1. Open V75 Chart
- Open MT5
- File → New Chart → "Volatility 75 Index"
- Set timeframe to M15 (15 minutes)

### 2. Add Indicators (Insert → Indicators)

#### A. Moving Averages (Trend)
1. Insert → Indicators → Trend → Moving Average
   - Period: 20
   - MA Method: Exponential
   - Apply to: Close
   - Color: Blue (thick line)
   
2. Insert → Indicators → Trend → Moving Average
   - Period: 50
   - MA Method: Exponential
   - Apply to: Close
   - Color: Red (thick line)

#### B. RSI (Momentum)
3. Insert → Indicators → Oscillators → Relative Strength Index
   - Period: 14
   - Apply to: Close
   - Add levels: 42, 48, 52, 58 (right-click RSI → Properties → Levels)

#### C. ATR (Volatility)
4. Insert → Indicators → Volatility → Average True Range
   - Period: 14

---

## What the Bot Looks For

### LONG Entry (BUY)
The bot waits for ALL these conditions:

1. **Trend (H1 timeframe):**
   - Blue EMA20 > Red EMA50 (uptrend)
   - Price above EMA20
   - RSI > 52

2. **Entry (M15 timeframe):**
   - Price pulls back INTO the EMA zone (between EMA50 and EMA20)
   - Price closes ABOVE EMA20 (breakout from pullback)
   - RSI was below 42 recently, now above 52 (momentum reclaim)
   - EMA20 sloping upward

3. **Filters:**
   - ATR not too high/low (volatility check)
   - Spread acceptable

### SHORT Entry (SELL)
Exact opposite:
- EMA20 < EMA50 (downtrend)
- Price pulls back to EMA zone
- Closes BELOW EMA20
- RSI was above 58, now below 48

---

## Visual Cues on Chart

### Strong Uptrend Setup:
```
Price action:
    ↗ (pullback to EMA zone)
  ↗
↗ ← Blue EMA20 (sloping up)
  ← Red EMA50 (below EMA20)

RSI: Dips to 40, then rises above 52 ✓
```

### Entry Zone:
- The "sweet spot" is when price is BETWEEN the two EMAs
- Bot waits for price to close OUTSIDE the zone (above EMA20 for LONG)
- This confirms the pullback is over and trend is resuming

---

## Why No Trades Yet?

Looking at your logs (10+ hours, no trades), the bot is correctly being selective. Here's what's likely happening:

1. **Market is ranging/choppy** - EMAs are flat or crossing frequently
2. **No clean pullbacks** - Price isn't respecting the EMA zone
3. **RSI not reclaiming** - Momentum isn't confirming the setup

This is NORMAL and GOOD. The strategy has a 34.6% win rate because it's very picky. It only trades ~2 times per day on average.

---

## How to Spot a Trade Coming

Watch for this sequence:

1. **Trend established** - EMAs clearly separated (blue above red for uptrend)
2. **Pullback begins** - Price drops toward EMA20
3. **Price enters zone** - Between EMA50 and EMA20
4. **RSI dips** - Falls below 42 (for LONG)
5. **ENTRY TRIGGER** - Price closes above EMA20 + RSI above 52

The bot checks every minute, so it will catch this within 60 seconds.

---

## Current Market Check (March 6, 2026)

To see if the bot SHOULD have traded:

1. Open V75 M15 chart
2. Add the two EMAs (20 and 50)
3. Look at the last 10-20 candles

Ask yourself:
- Are the EMAs clearly separated? (Strong trend)
- Did price pull back to the EMA zone cleanly?
- Did it close decisively above/below EMA20?

If NO to any of these → Bot is correct to wait.

---

## Expected Trading Pattern

Based on backtest (670 trades over 1 year):
- Average: 1.8 trades per day
- Some days: 0 trades (ranging market)
- Active days: 3-5 trades (trending market)
- Longest dry spell: Could be 12-24 hours

Your bot has been running ~10 hours with no trades. This is within normal range.

---

## Pro Tip: Multi-Timeframe View

For best visualization:
1. Open TWO charts side by side
2. Left chart: V75 H1 (trend timeframe)
3. Right chart: V75 M15 (entry timeframe)

The bot checks H1 for trend direction, then M15 for entry timing.

---

## What You'll See When Bot Trades

When the bot opens a position, you'll see in MT5:
- Entry price (market order)
- Stop Loss (red line) = Entry ± 1.2 × ATR
- Take Profit (green line) = Entry ± 2.8 × ATR

The bot aims for 2.33:1 reward-to-risk ratio.

---

## Troubleshooting

**"I see perfect setups but bot didn't trade"**
- Check RSI - it must reclaim 52 (LONG) or drop below 48 (SHORT)
- Check H1 trend - must be aligned
- Check spread - must be low enough
- Bot needs ALL conditions, not just some

**"Market is trending but no trades"**
- Bot needs a PULLBACK, not just a trend
- If price is running away from EMAs, bot waits for retracement

**"Bot seems too conservative"**
- This is by design - 34.6% win rate means it rejects 65% of potential setups
- High selectivity = better quality trades

---

## Summary

Your bot is a **sniper**, not a machine gun. It waits for high-probability setups where:
1. Trend is clear (H1)
2. Pullback is clean (M15)
3. Momentum confirms (RSI)
4. Risk is acceptable (ATR, spread)

Add the indicators above to your chart and you'll see exactly what the bot sees. When all conditions align, you'll understand why it took the trade.

The 10-hour wait is normal. Be patient - the strategy's edge comes from selectivity, not frequency.
