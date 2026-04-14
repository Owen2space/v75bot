# V75 Trading Bot

Automated trading bot for V75 (Volatility 75 Index) with web dashboard.

## Features

- V75 automated trading strategy
- Real-time web dashboard
- Risk management system
- Backtesting capabilities
- MT5 integration

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure credentials:
```bash
cp .env.example .env
# Edit .env with your MT5 credentials
```

3. Start the web dashboard:
```bash
python start_ui.py
```

4. Run the bot:
```bash
python main.py --config config/config_v75_only.yaml --mode paper
```

## Configuration

Edit `config/config_v75_only.yaml` to adjust:
- Risk per trade
- Max trades per day
- Stop loss / Take profit levels

## Backtest

```bash
python backtest_v75_jan_mar.py
```

## Disclaimer

Trading involves risk. Use at your own risk. Past performance does not guarantee future results.

## License

MIT
