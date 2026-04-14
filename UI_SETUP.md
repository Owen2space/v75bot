# V75 Trading Bot - Modern Web UI Setup

## Overview

A modern, real-time web dashboard for monitoring and controlling your V75 trading bot.

## Features

✨ **Real-time Updates**
- Live account balance and equity
- Open positions with P&L
- Trade history
- Win rate and profit factor stats

🎨 **Modern Design**
- Dark theme optimized for trading
- Responsive layout (works on mobile)
- Smooth animations
- Clean, professional interface

📊 **Performance Tracking**
- Account balance chart
- Daily P&L tracking
- Win rate statistics
- Trade history filtering

🎮 **Bot Control**
- Start/Stop bot from UI
- View current configuration
- Monitor connection status
- Real-time position updates

## Installation

### 1. Install UI Dependencies

```bash
pip install -r ui/requirements.txt
```

Or install individually:
```bash
pip install flask flask-socketio python-socketio pyyaml pandas
```

### 2. Start the Web UI

```bash
python start_ui.py
```

### 3. Open Dashboard

Open your browser and go to:
```
http://localhost:5000
```

## Dashboard Sections

### 📊 Stats Cards (Top)
- **Account Balance**: Current balance with daily change
- **Equity**: Current equity including open positions
- **Today's P&L**: Profit/loss for today
- **Win Rate**: Success rate with total trades

### 📈 Open Positions
- Real-time position monitoring
- Entry price, current price, P&L
- Stop loss and take profit levels
- Position type (BUY/SELL)

### 📜 Trade History
- Recent trades with results
- Filter by time period (1, 7, 30 days)
- Profit/loss per trade
- Trade details (price, volume, time)

### 📉 Performance Chart
- Visual account balance history
- Track growth over time

### ⚙️ Bot Configuration
- Max trades per day
- Risk per trade
- Max open positions
- Daily loss limit

## Usage

### Starting the Bot

1. Click the **"Start Bot"** button in the top-right
2. Bot will begin scanning for V75 signals
3. Status badge will show "Connected" when active

### Stopping the Bot

1. Click the **"Stop Bot"** button
2. Bot will stop opening new positions
3. Existing positions remain open

### Monitoring Trades

- **Green** = Profitable positions/trades
- **Red** = Losing positions/trades
- Positions update every 2 seconds
- History updates every 10 seconds

## Technical Details

### Architecture

```
start_ui.py          # Entry point
ui/
├── app.py           # Flask backend with WebSocket
├── templates/
│   └── dashboard.html  # Main UI template
└── static/
    ├── style.css    # Modern dark theme
    └── script.js    # Real-time updates
```

### API Endpoints

- `GET /` - Dashboard page
- `GET /api/status` - Bot status and stats
- `GET /api/positions` - Open positions
- `GET /api/history?days=7` - Trade history
- `GET /api/config` - Bot configuration

### WebSocket Events

- `connect` - Client connected
- `start_bot` - Start trading bot
- `stop_bot` - Stop trading bot
- `bot_status` - Bot status updates

## Customization

### Change Port

Edit `start_ui.py`:
```python
socketio.run(app, host='0.0.0.0', port=8080)  # Change 5000 to 8080
```

### Change Theme Colors

Edit `ui/static/style.css`:
```css
:root {
    --primary: #6366f1;  /* Change primary color */
    --success: #10b981;  /* Change success color */
    --danger: #ef4444;   /* Change danger color */
}
```

### Adjust Refresh Rate

Edit `ui/static/script.js`:
```javascript
// Change from 2000ms (2 seconds) to 5000ms (5 seconds)
setInterval(() => {
    updateStatus();
    loadPositions();
}, 5000);
```

## Troubleshooting

### Port Already in Use

If port 5000 is busy:
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Or change port in start_ui.py
```

### MT5 Not Connected

1. Check MT5 is running
2. Verify credentials in `.env`
3. Check MT5 allows automated trading
4. Restart MT5 and refresh dashboard

### No Data Showing

1. Ensure bot has been running
2. Check if trades have been executed
3. Verify MT5 connection in dashboard
4. Check browser console for errors (F12)

### WebSocket Not Connecting

1. Check firewall settings
2. Try accessing via `http://127.0.0.1:5000`
3. Clear browser cache
4. Check server logs for errors

## Running in Background

### Windows (Silent Mode)

Create `start_ui_silent.vbs`:
```vbscript
Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "python start_ui.py", 0, False
```

Double-click to run silently.

### Linux/Mac (Background)

```bash
nohup python start_ui.py > ui.log 2>&1 &
```

Stop with:
```bash
pkill -f start_ui.py
```

## Security Notes

⚠️ **Important Security Considerations:**

1. **Local Network Only**: By default, UI is accessible on local network
2. **No Authentication**: Dashboard has no login (add if exposing publicly)
3. **Sensitive Data**: Account balance and trades are visible
4. **Production Use**: Add authentication before exposing to internet

### Adding Basic Authentication (Optional)

Install:
```bash
pip install flask-httpauth
```

Add to `ui/app.py`:
```python
from flask_httpauth import HTTPBasicAuth
auth = HTTPBasicAuth()

users = {
    "admin": "your-password-here"
}

@auth.verify_password
def verify_password(username, password):
    if username in users and users[username] == password:
        return username

@app.route('/')
@auth.login_required
def index():
    return render_template('dashboard.html')
```

## Next Steps

1. ✅ Start the UI: `python start_ui.py`
2. ✅ Open browser: `http://localhost:5000`
3. ✅ Start the bot from dashboard
4. ✅ Monitor your V75 trades in real-time

## Screenshots

The dashboard features:
- 🌙 Dark theme optimized for long trading sessions
- 📱 Responsive design for mobile monitoring
- ⚡ Real-time updates without page refresh
- 🎨 Modern gradient accents and smooth animations
- 📊 Clean data visualization

Enjoy your modern trading dashboard! 🚀
