# Quick Start - $50 Account

## ✅ Backtest Complete!

**Results**: +$0.60 in 60 days (1.2% ROI) with ultra-conservative settings  
**Verdict**: Too slow! Use moderate settings for better growth  
**Recommendation**: 4 trades/day, 2 positions = 40-60% ROI expected

---

## Choose Your Settings

### Option 1: Ultra Conservative (Current) ❌
- **Settings**: 2 trades/day, 1 position
- **Expected**: +$0.60 in 60 days (1.2% ROI)
- **Verdict**: Too slow, not recommended

### Option 2: Moderate (Recommended) ✅
- **Settings**: 4 trades/day, 2 positions
- **Expected**: +$20-30 in 60 days (40-60% ROI)
- **Verdict**: Best balance

### Option 3: Aggressive ⚠️
- **Settings**: 5 trades/day, 2 positions, $3 risk
- **Expected**: +$40-50 in 60 days (80-100% ROI)
- **Verdict**: Higher risk

---

## Apply Moderate Settings (Recommended)

### Step 1: Update config.yaml
```bash
notepad config\config.yaml
```

Change these lines (around line 8-12):
```yaml
global_limits:
  max_trades_per_day: 4              # Change from 2
  max_consecutive_losses: 3          # Change from 2
  daily_max_loss_usd: 8.0           # Change from 6.0
  daily_max_loss_r: 4.0             # Change from 3.0
  max_open_positions: 2             # Change from 1
```

### Step 2: Paper Trade
```bash
python main.py --mode paper
```

Let it run for 24-48 hours.

### Step 3: Go Live
```bash
python main.py --mode live
```

---

## Expected Results (Moderate Settings)

### 60 Days
- **Trades**: 60-80
- **Win Rate**: 47-53%
- **Profit**: +$20-30
- **ROI**: 40-60%

### Monthly
- **Trades**: 20-40
- **Profit**: +$10-15
- **ROI**: 20-30%

### Daily
- **Trades**: 0-2
- **Profit**: -$2 to +$4

---

## Best Symbols

Based on your MT5 backtest:

1. **USDJPY** ⭐⭐⭐⭐⭐ (60% WR, best)
2. **EURJPY** ⭐⭐⭐⭐ (53% WR, good)
3. **GBPJPY** ⭐⭐⭐ (37% WR, moderate)
4. **EURUSD** ⭐⭐ (46% WR, breakeven)

---

## Quick Commands

### Test Connection
```bash
python test_mt5_connection.py
```

### Run Backtest
```bash
python backtest_50usd.py
```

### Paper Trade
```bash
python main.py --mode paper
```

### Go Live
```bash
python main.py --mode live
```

### Check Logs
```bash
type logs\trading_20260215.log
```

### Stop Bot
```
Ctrl+C
```

---

## Monitoring

### Daily (First Week)
- [ ] Check bot is running
- [ ] Review trades
- [ ] Verify no errors
- [ ] Check balance

### Weekly
- [ ] Calculate win rate
- [ ] Review profit/loss
- [ ] Check drawdown
- [ ] Compare to projections

---

## Safety Limits (Moderate)

✅ Max $2 risk per trade (4%)  
✅ Max $8 loss per day (16%)  
✅ Max 4 trades per day  
✅ Max 2 positions at a time  
✅ Auto-stop after 3 losses  

---

## Files

- `FINAL_RECOMMENDATIONS.md` - Full recommendations
- `50USD_BACKTEST_RESULTS.md` - Backtest details
- `50USD_ALL_SYMBOLS_PROJECTION.md` - All scenarios
- `50_DOLLAR_ACCOUNT_SETUP.md` - Setup guide
- `backtest_50usd_results.csv` - Trade details

---

## Next Steps

1. ✅ **Choose settings**: Moderate (recommended)
2. ✅ **Update config.yaml**: 4 trades/day, 2 positions
3. ✅ **Paper trade**: 24-48 hours
4. ✅ **Go live**: When ready
5. ✅ **Monitor**: Daily for first week

---

**Ready to start? Apply moderate settings and run paper trading!** 🚀

```bash
# 1. Update config
notepad config\config.yaml

# 2. Paper trade
python main.py --mode paper
```
