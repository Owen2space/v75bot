# Regime Filter Decision - V75 Strategy

## Question
Should we add a regime filter to the V75 strategy, or keep it as-is?

---

## Testing Summary

We tested 16 different filter configurations:
- ATR absolute thresholds (300, 400, 500, 600)
- ATR ratio thresholds (1.05, 1.10, 1.15)
- ADX thresholds (15, 20, 25)
- ATR percentile filters (40th, 50th, 60th)
- Consecutive loss filters (3, 4, 5 losses)

---

## Results

### Best Filter Found
**ATR(20) > ATR(50) × 1.10**

**Performance:**
- Trades: 19 (vs 671 baseline)
- Win Rate: 47.4% (vs 34.7% baseline)
- Profit: $22 (vs $211 baseline)
- Profit Factor: 2.10 (vs 1.24 baseline)

**Looks amazing, right? But...**

---

## The Problem: Sample Size

### Statistical Reality
- **19 trades is NOT statistically significant**
- Need minimum 30 trades, preferably 100+
- 95% confidence interval: [27.3%, 68.3%] - overlaps baseline
- Results could easily be random luck

### The Trade-Off
| Metric | Baseline | Filtered | Change |
|--------|----------|----------|--------|
| Trades/Year | 671 | 19 | -97.2% |
| Annual Profit | $211 | $22 | -89.6% |
| Profit Factor | 1.24 | 2.10 | +69.4% |
| Win Rate | 34.7% | 47.4% | +12.7% |

**You're trading:**
- 89.6% less profit
- 97.2% fewer opportunities
- For a PF improvement that might be random luck

---

## Why Filters Don't Work for V75

### 1. V75 is Synthetic
- Not a real market with regime changes
- Volatility is algorithmically generated
- Doesn't have "choppy" vs "trending" periods like forex

### 2. All Filters Reduced Performance
- 15 out of 16 filters made things worse
- The one "winner" has only 19 trades (not reliable)
- Even moderate filters (ADX > 15) reduced profit

### 3. Your Strategy Already Adapts
- Confidence scoring system filters bad setups
- ATR-based stops adapt to volatility
- Multiple timeframe confirmation
- The strategy IS the filter

---

## Professional Recommendation

### ❌ DO NOT ADD REGIME FILTER

**Reasons:**
1. **No real improvement** - Best filter reduces profit by 90%
2. **Sample size too small** - 19 trades is not statistically valid
3. **V75 doesn't need it** - Synthetic instrument, consistent behavior
4. **Baseline is proven** - 671 trades, $211 profit, validated

### ✅ KEEP BASELINE STRATEGY

**Why:**
- 671 trades = statistically significant sample
- $211 annual profit (realistic: $84-126 live)
- 1.24 PF = thin but real edge
- Already validated through robustness testing

---

## What About the Recent Hot Period?

**Jan-Feb 2026 Performance:**
- 45% win rate, 1.91 PF
- This was likely a favorable volatility period
- NOT because you need a filter
- Expect reversion to 35% WR, 1.24 PF

**The lesson:**
- Performance will fluctuate naturally
- Don't chase recent results
- Trust the long-term statistics (671 trades)

---

## Alternative Improvements

Instead of regime filtering, consider:

### 1. ML Enhancement (Recommended)
- Use ML to predict trade quality
- Filter based on win probability
- Target: PF 1.24 → 1.40+
- See: `.kiro/specs/ml-trading-enhancement/requirements.md`

### 2. Volatility-Based Position Sizing
```python
if ATR < 400:
    risk = $1.50  # Low vol
elif ATR > 600:
    risk = $2.50  # High vol
else:
    risk = $2.00  # Normal
```
- Doesn't filter trades
- Adjusts risk based on conditions
- Maintains trade frequency

### 3. Drawdown Protection
```python
if consecutive_losses >= 5:
    pause_trading_for_1_day()
```
- Protects capital during bad streaks
- Doesn't reduce long-term trades
- Psychological benefit

---

## The Math

### Baseline Strategy
- 671 trades/year
- $0.31 EV per trade
- 671 × $0.31 = $208 expected annual profit
- Actual: $211 (matches expectation)

### Best Filter
- 19 trades/year
- $1.16 EV per trade
- 19 × $1.16 = $22 expected annual profit
- But: Only 19 samples, high variance

**Which would you rather have?**
- 671 opportunities to make $0.31 each = $211
- 19 opportunities to make $1.16 each = $22

The answer is obvious.

---

## Final Decision

### KEEP BASELINE STRATEGY (NO FILTER)

**Rationale:**
1. V75 is synthetic - doesn't benefit from regime filtering
2. All tested filters either reduced profit or had too few trades
3. Baseline is statistically validated (671 trades)
4. Recent hot period will naturally revert to mean
5. Better improvements available (ML, position sizing)

**Action Items:**
1. ✅ Use `config/config_v75_only.yaml` (no filter)
2. ✅ Start paper trading to validate live performance
3. ✅ Monitor for 2-4 weeks before going live
4. ✅ Consider ML enhancement as next major upgrade

---

## If You Still Want to Try a Filter...

**Least harmful option:** ADX > 15
- 595 trades (vs 671 baseline)
- $163 profit (vs $211 baseline)
- 1.21 PF (vs 1.24 baseline)
- Only -11% trade reduction
- Only -23% profit reduction

But honestly? **Not worth it.**

The 3% PF loss and 23% profit reduction for "slightly better quality" trades is a bad trade-off.

---

## Conclusion

Your instinct to question the regime filter was correct. The testing proves:

**Regime filtering does NOT improve V75 performance.**

Keep the baseline strategy. It's mathematically sound, statistically validated, and ready to trade.

If you want to improve performance, focus on:
1. ML enhancement (predict trade quality)
2. Better position sizing (adapt to volatility)
3. Psychological discipline (don't modify during drawdowns)

Not on filtering out trades.

---

*Analysis Date: March 4, 2026*  
*Recommendation: Keep baseline, no regime filter*  
*Next Step: Paper trade for 2-4 weeks*
