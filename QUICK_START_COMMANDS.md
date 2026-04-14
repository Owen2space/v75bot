# Quick Start Commands - Test on MT5

## Step 1: Setup (One-time)

```bash
# 1. Copy environment template
copy .env.example .env

# 2. Edit .env with your MT5 credentials
notepad .env

# Add these lines:
# MT5_LOGIN=your_account_number
# MT5_PASSWORD=your_password
# MT5_SERVER=your_broker_server
```

## Step 2: Test Connection

```bash
# Test if MT5 connection works
python test_mt5_connection.py
```

**Expected Output:**
```
✅ SUCCESS! MT5 is ready for trading.
Available symbols: XAUUSD, EURJPY, GBPJPY, EURUSD, USDJPY
```

## Step 3: Run Paper Mode (Testing)

```bash
# Start bot in paper mode (NO REAL TRADES)
python main.py --mode paper
```

**What happens:**
- Bot analyzes real market data
- Generates signals
- Tracks performance
- Does NOT place real orders
- Safe for testing!

## Step 4: Monitor (Let it run 24-48 hours)

**Check logs:**
```bash
# View today's trading log
type logs\trading_20260215.log

# View trade journal
python -c "import pandas as pd; print(pd.read_csv('logs/journal_20260215.csv'))"
```

## Step 5: Go Live (When Ready)

```bash
# Start bot in LIVE mode (REAL TRADES)
python main.py --mode live
```

**⚠️ IMPORTANT:**
- Only go live after 24-48 hours of paper testing
- Start with SMALL position sizes (0.01 lots)
- Monitor closely for first week
- Set strict daily loss limits

---

## Common Commands

### Start Bot
```bash
python main.py --mode paper   # Testing
python main.py --mode live    # Real trading
```

### Stop Bot
```
Press Ctrl+C
```

### Check Status
```bash
# View logs
type logs\trading_20260215.log

# View trades
python -c "import pandas as pd; df = pd.read_csv('logs/journal_20260215.csv'); print(df)"
```

### Run Tests
```bash
pytest
```

---

## Troubleshooting

### "MT5 initialization failed"
1. Check MT5 is running
2. Enable "Algo Trading" button (should be green)
3. Check .env credentials
4. Run: `python test_mt5_connection.py`

### "No trades"
1. Check if in trading hours (London/NY sessions)
2. Wait - bot is selective (1-4 trades/day)
3. Check logs for signals
4. Verify symbols in Market Watch

### "Connection error"
1. Restart MT5
2. Check internet connection
3. Verify broker server is online
4. Re-run connection test

---

## Quick Reference

| Command | Purpose |
|---------|---------|
| `python test_mt5_connection.py` | Test MT5 connection |
| `python main.py --mode paper` | Paper trading (safe) |
| `python main.py --mode live` | Live trading (real) |
| `type logs\trading_*.log` | View logs |
| `pytest` | Run tests |

---

## Safety Checklist

Before going live:
- [ ] Tested in paper mode for 24-48 hours
- [ ] No errors in logs
- [ ] Comfortable with bot behavior
- [ ] Position sizes set correctly (0.01 lots)
- [ ] Daily loss limits configured
- [ ] MT5 "Algo Trading" enabled
- [ ] Sufficient account balance

---

**Need help? Check MT5_SETUP_GUIDE.md for detailed instructions!**
