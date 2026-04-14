# Quick Start - V75 Trading Bot UI

## ✅ Installation Complete!

Dependencies are installed. You're ready to go!

## 🚀 Start the Dashboard

Simply run:
```bash
python start_ui.py
```

The dashboard will:
- ✓ Start the web server on port 5000
- ✓ Automatically open your browser
- ✓ Show real-time trading data

## 📱 Access the Dashboard

If browser doesn't open automatically:
```
http://localhost:5000
```

## 🎮 Using the Dashboard

### First Time Setup
1. Make sure MT5 is running
2. Ensure your bot credentials are in `.env`
3. Start the dashboard: `python start_ui.py`
4. Click "Start Bot" in the top-right corner

### Dashboard Features

**📊 Top Stats Cards:**
- Account Balance (with daily change)
- Current Equity
- Today's P&L
- Win Rate & Total Trades

**📈 Open Positions:**
- Live P&L updates every 2 seconds
- Entry/Current price
- Stop Loss & Take Profit levels
- Position type (BUY/SELL)

**📜 Trade History:**
- Recent trades with results
- Filter by: Today, 7 days, 30 days
- Profit/loss per trade

**⚙️ Configuration:**
- Max trades per day: 3
- Risk per trade: $2
- Max positions: 1
- Daily loss limit: $8

## 🛑 Stopping the Dashboard

Press `Ctrl+C` in the terminal where the server is running.

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Find and kill process on port 5000
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### MT5 Not Connected
1. Check MT5 is running
2. Verify `.env` credentials
3. Enable "AutoTrading" in MT5
4. Refresh the dashboard

### No Data Showing
- Wait a few seconds for data to load
- Check if bot has executed any trades
- Verify MT5 connection status (top-left badge)

## 💡 Tips

1. **Keep MT5 Running**: Dashboard needs MT5 to fetch data
2. **Monitor Daily**: Check P&L and positions regularly
3. **Respect Limits**: Bot enforces daily loss limits automatically
4. **Paper Trade First**: Test with paper trading before going live

## 🎨 What You'll See

- **Green** = Profitable positions/trades
- **Red** = Losing positions/trades
- **Blue Badge** = Number of open positions
- **Status Dot** = Connection status (pulsing = connected)

## 📊 Real-Time Updates

- Position P&L: Every 2 seconds
- Account stats: Every 2 seconds
- Trade history: Every 10 seconds
- No page refresh needed!

## 🚀 Next Steps

1. Start the dashboard: `python start_ui.py`
2. Wait for browser to open
3. Click "Start Bot" button
4. Monitor your V75 trades in real-time!

Enjoy your modern trading dashboard! 🎯
