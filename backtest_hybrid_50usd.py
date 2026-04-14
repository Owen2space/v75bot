# -*- coding: utf-8 -*-
"""
Backtest Hybrid Strategy on $50 Account
"""
import pandas as pd
import numpy as np
import yaml
from src.strategies.smc_strategy import SMCStrategy
from src.strategies.forex_strategy import ForexStrategy
from src.strategies.v75_strategy import V75Strategy

def load_config():
    with open('config/config.yaml', 'r') as f:
        return yaml.safe_load(f)

class HybridBacktest:
    def __init__(self, config, initial_balance=50.0):
        self.config = config
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.max_risk_per_trade = 2.0
        self.max_daily_loss = 6.0
        self.max_open_positions = 2
        self.max_trades_per_day = 4
        self.trades = []
        self.open_positions = []
        self.daily_trades = 0
        self.daily_pnl = 0.0
        self.current_date = None
        
        confidence_config = config['confidence']
        self.smc_strategy = SMCStrategy(config['mt5']['symbols']['XAUUSD'], confidence_config, None)
        self.forex_strategy = ForexStrategy(config['mt5']['symbols']['XAUUSD'], confidence_config, None)
        self.v75_strategy = V75Strategy(config['deriv']['symbols']['V75'], confidence_config, None)
    
    def reset_daily_limits(self, current_date):
        if self.current_date != current_date:
            self.current_date = current_date
            self.daily_trades = 0
            self.daily_pnl = 0.0
    
    def can_trade(self):
        if self.daily_trades >= self.max_trades_per_day:
            return False
        if self.daily_pnl <= -self.max_daily_loss:
            return False
        if len(self.open_positions) >= self.max_open_positions:
            return False
        if self.balance <= self.initial_balance * 0.5:
            return False
        return True
    
    def check_exits(self, symbol, current_candle):
        current_price = current_candle['close']
        for pos in self.open_positions[:]:
            if pos['symbol'] != symbol:
                continue
            hit_sl = False
            hit_tp = False
            if pos['direction'] == 'LONG':
                if current_price <= pos['sl']:
                    hit_sl = True
                    exit_price = pos['sl']
                elif current_price >= pos['tp1']:
                    hit_tp = True
                    exit_price = pos['tp1']
            else:
                if current_price >= pos['sl']:
                    hit_sl = True
                    exit_price = pos['sl']
                elif current_price <= pos['tp1']:
                    hit_tp = True
                    exit_price = pos['tp1']
            if hit_sl or hit_tp:
                if symbol == 'V75':
                    pnl = (exit_price - pos['entry']) * pos['lot_size'] * 1000 if pos['direction'] == 'LONG' else (pos['entry'] - exit_price) * pos['lot_size'] * 1000
                else:
                    pnl = (exit_price - pos['entry']) * pos['lot_size'] * 100 if pos['direction'] == 'LONG' else (pos['entry'] - exit_price) * pos['lot_size'] * 100
                self.balance += pnl
                self.daily_pnl += pnl
                trade = {**pos, 'exit_time': current_candle['time'], 'exit_price': exit_price, 'exit_type': 'SL' if hit_sl else 'TP1', 'pnl': pnl, 'balance': self.balance}
                self.trades.append(trade)
                self.open_positions.remove(pos)
    
    def process_signal(self, symbol, strategy_type, signal_type, direction, score, details, current_candle):
        if not self.can_trade():
            return
        entry_price = current_candle['close']
        atr = details.get('atr', 0.5)
        if strategy_type == 'SMC':
            sl, tp1, tp2 = self.smc_strategy.calculate_levels(direction, entry_price, atr, details)
        elif symbol == 'V75':
            sl, tp1, tp2 = self.v75_strategy.calculate_levels(direction, entry_price, atr, details)
        else:
            sl, tp1, tp2 = self.forex_strategy.calculate_levels(direction, entry_price, atr, details)
        if symbol == 'XAUUSD':
            sl_distance = abs(entry_price - sl)
            sl = entry_price - (sl_distance * 2.0) if direction == 'LONG' else entry_price + (sl_distance * 2.0)
            tp1 = entry_price + (sl_distance * 3.0) if direction == 'LONG' else entry_price - (sl_distance * 3.0)
        lot_size = 0.001 if symbol == 'V75' else 0.01
        num_positions = 2 if signal_type == 'STRONG' else 1
        for _ in range(num_positions):
            pos = {'symbol': symbol, 'strategy': strategy_type, 'entry_time': current_candle['time'], 'direction': direction, 'signal_type': signal_type, 'entry': entry_price, 'sl': sl, 'tp1': tp1, 'tp2': tp2, 'lot_size': lot_size, 'score': score}
            self.open_positions.append(pos)
        self.daily_trades += 1

def backtest_symbol_smc(bt, symbol, h4_data, h1_data, m15_data):
    print(f"  {symbol}...", end='', flush=True)
    h4_df = pd.read_csv(h4_data)
    h1_df = pd.read_csv(h1_data)
    m15_df = pd.read_csv(m15_data)
    h4_df['time'] = pd.to_datetime(h4_df['time'])
    h1_df['time'] = pd.to_datetime(h1_df['time'])
    m15_df['time'] = pd.to_datetime(m15_df['time'])
    for i in range(200, len(m15_df), 10):
        current_time = m15_df.iloc[i]['time']
        bt.reset_daily_limits(current_time.date())
        bt.check_exits(symbol, m15_df.iloc[i])
        h4_hist = h4_df[h4_df['time'] <= current_time].copy()
        h1_hist = h1_df[h1_df['time'] <= current_time].copy()
        m15_hist = m15_df.iloc[:i+1].copy()
        if len(h4_hist) < 200 or len(h1_hist) < 100 or len(m15_hist) < 50:
            continue
        signal_type, direction, score, details = bt.smc_strategy.analyze(h4_hist, h1_hist, m15_hist, symbol)
        if signal_type and direction:
            bt.process_signal(symbol, 'SMC', signal_type, direction, score, details, m15_df.iloc[i])
    print(" Done")

def backtest_symbol_old(bt, symbol, trend_data, entry_data):
    print(f"  {symbol}...", end='', flush=True)
    trend_df = pd.read_csv(trend_data)
    entry_df = pd.read_csv(entry_data)
    trend_df['time'] = pd.to_datetime(trend_df['time'])
    entry_df['time'] = pd.to_datetime(entry_df['time'])
    sample_rate = 20 if symbol == 'V75' else 10
    for i in range(100, len(entry_df), sample_rate):
        current_time = entry_df.iloc[i]['time']
        bt.reset_daily_limits(current_time.date())
        bt.check_exits(symbol, entry_df.iloc[i])
        trend_hist = trend_df[trend_df['time'] <= current_time].copy()
        entry_hist = entry_df.iloc[:i+1].copy()
        if len(trend_hist) < 100 or len(entry_hist) < 50:
            continue
        if symbol == 'V75':
            signal_type, direction, score, details = bt.v75_strategy.analyze(trend_hist, entry_hist, symbol)
        else:
            signal_type, direction, score, details = bt.forex_strategy.analyze(trend_hist, entry_hist, symbol)
        if signal_type and direction:
            bt.process_signal(symbol, 'OLD', signal_type, direction, score, details, entry_df.iloc[i])
    print(" Done")

def main():
    config = load_config()
    bt = HybridBacktest(config, initial_balance=50.0)
    print("=" * 70)
    print("HYBRID STRATEGY BACKTEST - $50 ACCOUNT")
    print("=" * 70)
    print(f"Initial Balance: ${bt.initial_balance:.2f}")
    print(f"Max Risk Per Trade: ${bt.max_risk_per_trade:.2f} (4%)")
    print(f"Max Daily Loss: ${bt.max_daily_loss:.2f} (12%)")
    print("=" * 70)
    print("\nSMC STRATEGY SYMBOLS:")
    backtest_symbol_smc(bt, 'EURJPY', 'data/real/EURJPY_H4.csv', 'data/real/EURJPY_H1.csv', 'data/real/EURJPY_M15.csv')
    backtest_symbol_smc(bt, 'USDJPY', 'data/real/USDJPY_H4.csv', 'data/real/USDJPY_H1.csv', 'data/real/USDJPY_M15.csv')
    backtest_symbol_smc(bt, 'EURUSD', 'data/real/EURUSD_H4.csv', 'data/real/EURUSD_H1.csv', 'data/real/EURUSD_M15.csv')
    print("\nOLD STRATEGY SYMBOLS:")
    backtest_symbol_old(bt, 'XAUUSD', 'data/real/XAUUSD_H4.csv', 'data/real/XAUUSD_M15.csv')
    backtest_symbol_old(bt, 'GBPJPY', 'data/real/GBPJPY_H4.csv', 'data/real/GBPJPY_M15.csv')
    backtest_symbol_old(bt, 'V75', 'data/V75_M5.csv', 'data/V75_M1.csv')
    if bt.open_positions:
        for pos in bt.open_positions:
            bt.trades.append({**pos, 'exit_type': 'CLOSE', 'pnl': 0, 'balance': bt.balance})
    print("\n" + "=" * 70)
    print("RESULTS")
    print("=" * 70)
    if not bt.trades:
        print("No trades generated!")
        return
    df = pd.DataFrame(bt.trades)
    total_trades = len(df)
    winning_trades = len(df[df['pnl'] > 0])
    losing_trades = len(df[df['pnl'] <= 0])
    win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
    total_pnl = df['pnl'].sum()
    avg_win = df[df['pnl'] > 0]['pnl'].mean() if winning_trades > 0 else 0
    avg_loss = df[df['pnl'] <= 0]['pnl'].mean() if losing_trades > 0 else 0
    gross_profit = df[df['pnl'] > 0]['pnl'].sum()
    gross_loss = abs(df[df['pnl'] <= 0]['pnl'].sum())
    profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else 0
    final_balance = bt.balance
    roi = ((final_balance - bt.initial_balance) / bt.initial_balance * 100)
    df['cumulative'] = df['pnl'].cumsum()
    df['running_max'] = df['cumulative'].cummax()
    df['drawdown'] = df['cumulative'] - df['running_max']
    max_drawdown = df['drawdown'].min()
    max_dd_pct = (max_drawdown / bt.initial_balance * 100) if bt.initial_balance > 0 else 0
    print(f"\nACCOUNT PERFORMANCE:")
    print(f"Initial Balance: ${bt.initial_balance:.2f}")
    print(f"Final Balance: ${final_balance:.2f}")
    print(f"Total PnL: ${total_pnl:.2f}")
    print(f"ROI: {roi:.2f}%")
    print(f"Max Drawdown: ${max_drawdown:.2f} ({max_dd_pct:.2f}%)")
    print(f"\nTRADE STATISTICS:")
    print(f"Total Trades: {total_trades}")
    print(f"Winning Trades: {winning_trades}")
    print(f"Losing Trades: {losing_trades}")
    print(f"Win Rate: {win_rate:.2f}%")
    print(f"Avg Win: ${avg_win:.2f}")
    print(f"Avg Loss: ${avg_loss:.2f}")
    print(f"Profit Factor: {profit_factor:.2f}")
    print(f"\nSTRATEGY BREAKDOWN:")
    for strategy in ['SMC', 'OLD']:
        strat_df = df[df['strategy'] == strategy]
        if len(strat_df) > 0:
            strat_trades = len(strat_df)
            strat_wins = len(strat_df[strat_df['pnl'] > 0])
            strat_wr = (strat_wins / strat_trades * 100) if strat_trades > 0 else 0
            strat_pnl = strat_df['pnl'].sum()
            print(f"  {strategy}: {strat_trades} trades, {strat_wr:.1f}% WR, ${strat_pnl:.2f} PnL")
    print(f"\nSYMBOL BREAKDOWN:")
    for symbol in df['symbol'].unique():
        sym_df = df[df['symbol'] == symbol]
        sym_trades = len(sym_df)
        sym_wins = len(sym_df[sym_df['pnl'] > 0])
        sym_wr = (sym_wins / sym_trades * 100) if sym_trades > 0 else 0
        sym_pnl = sym_df['pnl'].sum()
        sym_strategy = sym_df.iloc[0]['strategy']
        print(f"  {symbol} ({sym_strategy}): {sym_trades} trades, {sym_wr:.1f}% WR, ${sym_pnl:.2f} PnL")
    print("\n" + "=" * 70)
    output_file = 'backtest_hybrid_50usd_results.csv'
    df.to_csv(output_file, index=False)
    print(f"\nResults saved to {output_file}\n")

if __name__ == '__main__':
    main()
