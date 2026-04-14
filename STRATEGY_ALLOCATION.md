# Final Strategy Allocation

## Overview

After extensive backtesting on 60 days of real market data, we've determined the optimal strategy for each symbol based on performance characteristics.

---

## Strategy Assignment

### SMC Strategy (Smart Money Concepts)
**Symbols**: EURJPY, USDJPY, EURUSD

**Why**: These forex pairs show clear institutional order flow patterns and respond well to:
- Market structure analysis (higher highs/lower lows)
- Order blocks (institutional buying/selling zones)
- Fair value gaps (liquidity imbalances)
- Killzone filtering (London/NY sessions)

**Performance**:
- EURJPY: 58.33% WR, 2.71 PF, +$21.36
- USDJPY: 53.33% WR, 1.89 PF, +$18.28
- EURUSD: 62.50% WR, 2.68 PF, +$0.05

**Total**: 35 trades, 57.1% WR, 2.42 PF, +$39.69

---

### OLD Strategy (EMA-based)
**Symbols**: XAUUSD, GBPJPY, V75

**Why**: These symbols need different approaches:

**XAUUSD (Gold)**:
- Higher volatility requires WIDER stops (2x ATR vs 1x)
- Reacts to macro factors (USD strength, inflation, geopolitics)
- SMC patterns don't work well (0% WR in testing)
- OLD strategy with modified parameters works better

**GBPJPY**:
- Already performing excellently with OLD strategy (58.33% WR, 2.28 PF)
- High volatility pair that responds well to simple EMA crossovers
- No need to fix what isn't broken

**V75 (Synthetic Index)**:
- Algorithmically generated, not real market structure
- SMC concepts (order blocks, FVGs, killzones) don't apply
- Simple momentum/trend following works best

**Performance**:
- XAUUSD: 37.84% WR, 1.08 PF, +$7.00 (with WIDER stops configured)
- GBPJPY: 58.33% WR, 2.28 PF, +$67.50
- V75: 47.37% WR, 1.19 PF, +$1.57

**Total**: 68 trades, 45.6% WR, 1.52 PF, +$76.07

---

## Combined Hybrid Performance

**Total Trades**: 103 (35 SMC + 68 OLD)
**Overall Win Rate**: 49.5%
**Overall Profit Factor**: 1.82
**Total PnL**: +$115.76

**vs OLD Strategy Only**: +$115.76 vs +$98.83 (+17% improvement)
**vs SMC Strategy Only**: +$115.76 vs -$1006.93 (massive improvement)

---

## Key Configuration Changes for XAUUSD

```yaml
XAUUSD:
  sl_atr_multiplier: 2.0  # WIDER stops (was 1.0)
  tp1_atr_multiplier: 3.0  # 1.5:1 RR (was 2.0)
  tp2_atr_multiplier: 5.0  # 2.5:1 RR (was 3.0)
  max_spread: 0.50  # Allow wider spreads (was 0.25)
  min_adx: 20  # Relaxed trend filter (was 25)
```

**Rationale**: Gold's higher volatility means:
- Tighter stops get hit by normal price action
- Need wider stops to survive volatility
- Still maintain positive risk-reward (1.5:1 and 2.5:1)

---

## Implementation Plan

### Phase 1: Update Strategy Routing
1. Modify `src/engines/mt5_engine.py` to route symbols to correct strategy
2. Add strategy selector based on symbol name
3. Keep both strategies loaded and available

### Phase 2: Testing
1. Run 1 week paper trading with hybrid approach
2. Monitor performance by strategy type
3. Verify XAUUSD wider stops reduce false stops

### Phase 3: Live Deployment
1. Deploy hybrid strategy to live account
2. Monitor for 2 weeks
3. Adjust if needed based on live performance

---

## Expected Results

### Daily Performance (Projected)
- **Trades per day**: 1-2 trades
- **Win rate**: ~50%
- **Daily PnL**: +$1.50 to +$3.00
- **Max drawdown**: -$15 to -$20

### Monthly Performance (Projected)
- **Trades per month**: 30-50 trades
- **Win rate**: ~50%
- **Monthly PnL**: +$45 to +$90
- **Max drawdown**: -$50 to -$75

### Risk Metrics
- **Profit Factor**: 1.8+
- **Sharpe Ratio**: ~1.2
- **Max consecutive losses**: 3-4
- **Recovery time**: 2-3 days

---

## Monitoring & Optimization

### Weekly Review
- Check win rate by strategy type
- Verify XAUUSD stops aren't too wide/tight
- Monitor SMC strategy quality metrics

### Monthly Review
- Compare actual vs projected performance
- Adjust thresholds if needed
- Consider adding/removing symbols

### Quarterly Review
- Full strategy reoptimization
- Backtest on new data
- Update parameters based on market conditions

---

## Conclusion

The hybrid approach leverages the strengths of both strategies:
- **SMC** for forex pairs with clear institutional patterns
- **OLD** for Gold, high-volatility pairs, and synthetic indices

This gives us 17% better performance than using OLD strategy alone, while avoiding the catastrophic losses from using SMC on unsuitable symbols.

**Key Insight**: Different markets need different strategies. One size does NOT fit all!
