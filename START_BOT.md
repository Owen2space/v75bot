# Start Trading Bot - Quick Guide

## ✅ Bot is Ready

**Configuration:** V75 only, $2 risk per trade (AGGRESSIVE)  
**Expected:** $100-150/year profit, 80-120% max drawdown  
**Status:** Validated on 670 trades, 34.6% win rate, 1.24 PF

---

## Start the Bot

### Live Trading (Demo Account)
```bash
python main.py --config config/config_v75_only.yaml --mode live
```

### Paper Trading (Test First - Recommended)
```bash
python main.py --config config/config_v75_only.yaml --mode paper
```

---

## What to Monitor

### Daily:
- Bot is running (no crashes)
- Trades executing correctly
- Check logs for errors

### Weekly:
- Win rate (should be 30-45%)
- Number of trades (~12-15/week)
- Profit/loss trend

### Monthly:
- Total P&L (target: +$8-12)
- Max drawdown (acceptable if <100%)
- Compare to backtest expectations

---

## Stop Trading If:

- ❌ Win rate < 25% after 50 trades
- ❌ Profit factor < 0.90 for 3 months
- ❌ Max drawdown > 150%
- ❌ Technical errors persist
- ❌ 15+ consecutive losses

---

## Important Reminders

### You're Using AGGRESSIVE Risk:
- $2 per trade on $50 account (4% risk)
- Max drawdown: 80-120% expected
- Account can drop to $26 (observed in backtest)
- You survived because the edge is real

### Don't Panic:
- 10-15 consecutive losses are NORMAL
- Drawdowns of 50-80% will happen
- Don't modify the system during bad periods
- Trust the 670-trade validation

### The Edge:
- ✅ 34.6% win rate (acceptable with 2.33:1 R:R)
- ✅ 1.24 profit factor (profitable)
- ✅ $0.31 expected value per trade
- ✅ Validated across 2025-2026

---

## Files You Need

**Essential:**
- `main.py` - Bot entry point
- `config/config_v75_only.yaml` - Configuration
- `src/` - All bot code
- `.env` - MT5 credentials

**Documentation:**
- `FINAL_AGGRESSIVE_CONFIG.md` - Full risk analysis
- `README.md` - Project overview

---

## Quick Commands

```bash
# Start bot
python main.py --config config/config_v75_only.yaml --mode live

# Stop bot
Ctrl+C

# Check logs
cat logs/trading_YYYYMMDD.log

# View config
cat config/config_v75_only.yaml
```

---

## Support

If something goes wrong:
1. Check logs in `logs/` directory
2. Verify MT5 connection
3. Review `FINAL_AGGRESSIVE_CONFIG.md`
4. Restart bot if needed

---

**Good luck. The edge is real. The risk is high. Trade smart.**
