# V75 Backtest Results: January - March 2026

## ⚠️ CRITICAL FINDINGS

**The backtest shows SIGNIFICANT LOSSES. The bot is NOT profitable with current settings on this data period.**

---

## 📊 Overall Performance

### Summary Statistics
- **Test Period**: January 1 - February 21, 2026 (52 days)
- **Total Trades**: 43
- **Win Rate**: 39.5% (17 wins, 26 losses)
- **Starting Balance**: $50.00
- **Final Balance**: -$683.77
- **Total P&L**: -$733.77
- **ROI**: -1,467.5% ❌

### Risk Metrics
- **Profit Factor**: 0.85 (LOSING - need >1.0)
- **Average Win**: $247.55
- **Average Loss**: -$190.08
- **Average R-Multiple**: -0.08 (negative expectancy)

---

## 📅 Monthly Breakdown

### January 2026
- **Trades**: 22
- **Win Rate**: 40.9%
- **P&L**: -$656.49
- **Status**: Heavy losses

### February 2026 (partial - until Feb 21)
- **Trades**: 21
- **Win Rate**: 38.1%
- **P&L**: -$77.29
- **Status**: Continued losses

---

## 🚪 Exit Analysis

| Exit Reason | Count | Percentage |
|-------------|-------|------------|
| Stop Loss (SL) | 20 | 46.5% |
| Time Exit | 19 | 44.2% |
| Take Profit 1 (TP1) | 4 | 9.3% |

**Key Issue**: Only 9.3% of trades hit TP1. Most trades either hit SL (46.5%) or timed out (44.2%).

---

## 🎯 Trading Points Analysis

### Best Trades (Top 5)

1. **Jan 15, 12:20** - LONG
   - Entry: 41,536.10 → Exit: 42,213.84
   - P&L: +$677.74 | R: +2.33 | Exit: TP1 ✓

2. **Jan 20, 12:20** - SHORT
   - Entry: 38,118.86 → Exit: 37,468.23
   - P&L: +$650.63 | R: +2.33 | Exit: TP1 ✓

3. **Jan 20, 17:20** - SHORT
   - Entry: 36,768.67 → Exit: 36,209.51
   - P&L: +$559.16 | R: +2.33 | Exit: TP1 ✓

4. **Feb 12, 05:20** - LONG
   - Entry: 26,086.62 → Exit: 26,516.86
   - P&L: +$430.24 | R: +2.33 | Exit: TP1 ✓

5. **Feb 3, 13:50** - LONG
   - Entry: 28,259.50 → Exit: 28,588.21
   - P&L: +$328.71 | R: +1.42 | Exit: TIME

**Pattern**: All 4 TP1 hits were big winners (2.33R). These are the only truly successful trades.

### Worst Trades (Top 5)

1. **Jan 13, 10:20** - SHORT
   - Entry: 38,868.07 → Exit: 39,219.51
   - P&L: -$351.44 | R: -1.00 | Exit: SL ✗

2. **Jan 4, 13:50** - SHORT
   - Entry: 43,067.99 → Exit: 43,397.85
   - P&L: -$329.85 | R: -1.00 | Exit: SL ✗

3. **Jan 1, 23:20** - LONG
   - Entry: 42,533.40 → Exit: 42,230.44
   - P&L: -$302.97 | R: -1.00 | Exit: SL ✗

4. **Jan 8, 05:20** - SHORT
   - Entry: 40,718.80 → Exit: 41,005.67
   - P&L: -$286.86 | R: -1.00 | Exit: SL ✗

5. **Jan 2, 06:50** - LONG
   - Entry: 42,456.97 → Exit: 42,183.60
   - P&L: -$273.37 | R: -1.00 | Exit: SL ✗

**Pattern**: All major losses hit stop loss at -1.00R. Stop losses are being hit frequently.

---

## 📈 Price Levels Where Bot Traded

### High Price Zones (40,000 - 44,000)
- **Period**: Early January
- **Trades**: 7 trades
- **Result**: 1 win, 6 losses (-$1,166.49)
- **Issue**: Bot struggled in high volatility zone

### Mid Price Zones (35,000 - 40,000)
- **Period**: Mid January
- **Trades**: 8 trades
- **Result**: 4 wins, 4 losses (+$1,117.90)
- **Best Performance**: This was the profitable zone

### Low Price Zones (25,000 - 35,000)
- **Period**: Late January - February
- **Trades**: 28 trades
- **Result**: 12 wins, 16 losses (-$685.18)
- **Issue**: Continued struggles in lower price range

---

## 🔍 What Went Wrong?

### 1. Low Win Rate (39.5%)
- Need at least 45% for this strategy to be profitable
- Current settings are too aggressive or market conditions changed

### 2. Poor Risk/Reward Execution
- Only 9.3% of trades hit TP1 (target)
- 46.5% hit stop loss (full loss)
- 44.2% timed out (small wins/losses)

### 3. Stop Loss Too Tight
- SL at 1.2 ATR is getting hit too often
- Market volatility exceeds the stop distance

### 4. Take Profit Too Far
- TP1 at 2.8 ATR is rarely reached
- Only 4 out of 43 trades hit target

### 5. Market Regime Change
- V75 price dropped from 44,000 to 25,000 (44% decline)
- Strategy may not adapt well to trending markets
- Better suited for ranging/choppy conditions

---

## 💡 Recommendations

### Immediate Actions

1. **DO NOT USE THESE SETTINGS FOR LIVE TRADING**
   - Current config loses money consistently
   - Need significant adjustments

2. **Adjust Stop Loss**
   - Increase from 1.2 ATR to 1.5-1.8 ATR
   - Give trades more breathing room

3. **Adjust Take Profit**
   - Reduce TP1 from 2.8 ATR to 2.0 ATR
   - Make targets more achievable

4. **Increase Confidence Threshold**
   - Raise from 3 to 4 or 5
   - Take only highest quality signals

5. **Add Trend Filter**
   - Avoid trading against strong trends
   - V75 was in strong downtrend (Jan-Feb)

### Testing Needed

Before going live, backtest with:
- **Wider stops**: 1.5-2.0 ATR
- **Closer targets**: 1.5-2.0 ATR
- **Higher confidence**: Score 5+ only
- **Trend filter**: Only trade with trend
- **Different period**: Test on ranging market data

---

## 📊 Trade Distribution

### By Direction
- **LONG**: 21 trades | WR: 38.1% | P&L: -$285.48
- **SHORT**: 22 trades | WR: 40.9% | P&L: -$448.29

Both directions losing money.

### By Time of Day
Most trades occurred during:
- **Asian Session** (00:00-08:00): Mixed results
- **London Session** (08:00-16:00): Mixed results
- **NY Session** (16:00-00:00): Mixed results

No clear time-of-day edge.

---

## 🎯 Key Takeaways

1. ✗ **Current settings are NOT profitable** on Jan-Mar 2026 data
2. ✗ **Win rate too low** (39.5% vs needed 45%+)
3. ✗ **Risk/reward not working** (0.85 profit factor)
4. ✓ **When it works, it works well** (4 TP1 hits = +$2,287)
5. ✗ **But losses are frequent** (20 SL hits = -$4,942)

---

## ⚠️ WARNING

**DO NOT trade live with these settings!**

The backtest clearly shows the strategy loses money during this period. You need to:
1. Adjust parameters (stops, targets, filters)
2. Re-backtest on different data
3. Achieve consistent profitability in backtests
4. Paper trade for 2-4 weeks
5. Only then consider live trading

---

## 📁 Detailed Data

Full trade-by-trade data saved in: `V75_BACKTEST_JAN_MAR_2026.csv`

Contains:
- Entry/exit times and prices
- Direction and signal scores
- P&L and R-multiples
- Exit reasons
- Running balance
- Rules that triggered each trade

---

**Conclusion**: The V75 strategy needs significant optimization before it can be used profitably. The Jan-Mar 2026 period was particularly challenging, possibly due to strong trending conditions that the strategy isn't designed to handle.
