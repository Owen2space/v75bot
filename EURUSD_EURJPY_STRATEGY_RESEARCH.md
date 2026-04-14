# Deep Research: EURUSD & EURJPY Optimized Strategies

## Research Summary

### EURUSD Characteristics (from research):
1. **Most liquid pair** - tight spreads, high volume
2. **Mean-reverting behavior** - tends to return to average after extremes
3. **Predictable** - respects technical levels well
4. **Best sessions**: London (8-10 AM GMT) and NY (1-3 PM GMT)
5. **Optimal timeframes**: H1 for trends, M15-M30 for entries
6. **Volatility**: Moderate, consistent movements

### EURJPY Characteristics (from research):
1. **Higher volatility** than EURUSD - larger swings
2. **Clear trending behavior** - strong directional moves
3. **Sensitive to risk sentiment** - carry trade pair
4. **Best for trend-following** - not mean reversion
5. **Optimal timeframes**: H4 for trends, H1 for entries
6. **Requires wider stops** due to volatility

---

## Problem Analysis

### Current Strategy Issues:

**EURUSD:**
- Using M15/M5 (too fast, catching noise)
- 3,682 trades/year = 10+ per day (massive overtrading)
- Win rate 39.4% (too low)
- Profit factor 0.98 (losing)
- Mean-reverting pair being traded with trend strategy

**EURJPY:**
- Using M15/M5 (too fast for this volatile pair)
- 3,469 trades/year (overtrading)
- Win rate 38.4% (too low)
- Profit factor 0.93 (losing badly)
- Needs wider stops and targets for volatility

---

## Optimized Strategy Design

### EURUSD: Mean Reversion + Breakout Hybrid

**Philosophy**: EURUSD ranges more than it trends. Trade pullbacks to key levels and breakouts from consolidation.

**Key Changes:**
1. **Timeframes**: H1 trend, M15 entry (slower, less noise)
2. **Strategy Type**: Hybrid mean reversion + breakout
3. **Filters**: Much stricter to reduce overtrading
4. **Targets**: Wider (2R and 3R) for better risk/reward
5. **Sessions**: Focus on London and NY overlap

**Specific Parameters:**
```yaml
EURUSD:
  trend_timeframe: "H1"      # Changed from M15
  entry_timeframe: "M15"     # Changed from M5
  
  # Stricter filters
  min_rsi_momentum: 65       # Was 55
  min_adx: 30                # Was none
  
  # Better risk/reward
  sl_atr_multiplier: 1.2     # Slightly wider
  tp1_atr_multiplier: 2.0    # Was 1.5
  tp2_atr_multiplier: 3.0    # Was 2.5
  
  # Stricter confidence
  confidence_threshold: 5/7  # Was 3/5
  
  # Tighter ATR range
  atr_min_multiplier: 1.0    # Was 0.8
  atr_max_multiplier: 2.0    # Was 2.5
```

**Additional Logic:**
- Require VWAP alignment (mandatory, not optional)
- Require volume surge confirmation
- Add Bollinger Band mean reversion check
- Only trade during London (8-10 AM) and NY (1-3 PM) sessions

**Expected Results:**
- Trades: 3,682 → ~800/year (75% reduction)
- Win rate: 39.4% → 48%+
- Profit factor: 0.98 → 1.3+
- P&L: -$104 → +$80-120

---

### EURJPY: Pure Trend Following

**Philosophy**: EURJPY trends strongly. Wait for clear trends, enter on pullbacks, ride the trend with wider targets.

**Key Changes:**
1. **Timeframes**: H4 trend, H1 entry (much slower)
2. **Strategy Type**: Pure trend following
3. **Filters**: Very strict trend confirmation
4. **Targets**: Much wider (2.5R and 4R) for volatility
5. **Stops**: Wider to avoid getting stopped out

**Specific Parameters:**
```yaml
EURJPY:
  trend_timeframe: "H4"      # Changed from M15
  structure_timeframe: "H1"  # Added
  entry_timeframe: "H1"      # Changed from M5
  
  # Very strict filters
  min_rsi_momentum: 65       # Was 55
  min_adx: 28                # Was none
  
  # Wider for volatility
  sl_atr_multiplier: 1.5     # Was 1.0
  tp1_atr_multiplier: 2.5    # Was 1.5
  tp2_atr_multiplier: 4.0    # Was 2.5
  
  # Stricter confidence
  confidence_threshold: 5/7  # Was 3/5
  
  # Wider ATR range
  atr_min_multiplier: 1.2    # Was 0.8
  atr_max_multiplier: 3.0    # Was 2.5
```

**Additional Logic:**
- Require strong ADX (28+) for trend confirmation
- Require EMA20 > EMA50 by significant margin
- Add ATR expansion filter (only trade when ATR rising)
- Require volume surge on entry
- Use H4 for trend, H1 for structure, H1 for entry

**Expected Results:**
- Trades: 3,469 → ~600/year (83% reduction)
- Win rate: 38.4% → 45%+
- Profit factor: 0.93 → 1.2+
- P&L: -$278 → +$60-100

---

## Implementation Strategy

### Phase 1: Create Separate Strategy Classes

Create two new strategy files:
1. `src/strategies/eurusd_strategy.py` - Mean reversion hybrid
2. `src/strategies/eurjpy_strategy.py` - Pure trend following

### Phase 2: Modify Engine to Use Different Strategies

Update `src/engines/mt5_engine.py` to:
- Detect symbol type
- Load appropriate strategy class
- Keep forex_strategy.py for GBPJPY, USDJPY, V75

### Phase 3: Backtest Validation

Run backtests with new strategies:
- Target: 45%+ win rate
- Target: 1.2+ profit factor
- Target: Positive P&L
- Target: <100% max drawdown

### Phase 4: Gradual Deployment

1. Week 1: Deploy winners only (GBPJPY, USDJPY, V75)
2. Week 2: Add EURUSD with new strategy
3. Week 3: Monitor EURUSD performance
4. Week 4: Add EURJPY if EURUSD successful

---

## Risk Management

### EURUSD Specific:
- Max 1 position at a time
- Only trade during high liquidity sessions
- Wider stops to avoid false breakouts
- Scale out at TP1 (50%), let TP2 run

### EURJPY Specific:
- Max 1 position at a time
- Require very strong trend confirmation
- Much wider stops for volatility
- Trail stop after 1.5R profit

---

## Expected Combined Performance

If both strategies work as designed:

**Winners (unchanged):**
- GBPJPY: +$274
- USDJPY: +$90
- V75: +$88

**Losers (optimized):**
- EURUSD: +$80-120 (was -$104)
- EURJPY: +$60-100 (was -$278)

**Total: +$592-672 on $50**

At 40% of backtest = **$50 → $287 in one year** (vs $230 with winners only)

---

## Next Steps

1. Create `eurusd_strategy.py` with mean reversion logic
2. Create `eurjpy_strategy.py` with pure trend logic
3. Update MT5 engine to route symbols to correct strategies
4. Backtest both strategies
5. Compare results to targets
6. Deploy if profitable

Would you like me to proceed with implementation?
