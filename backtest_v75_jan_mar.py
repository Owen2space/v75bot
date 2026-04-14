"""
V75 Backtest: January - March 2026
Detailed analysis with trade points and results
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import yaml
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.strategies.v75_strategy import V75Strategy
from src.indicators.indicators import Indicators

class SimpleLogger:
    def info(self, msg): print(f"[INFO] {msg}")
    def warning(self, msg): print(f"[WARN] {msg}")
    def error(self, msg): print(f"[ERROR] {msg}")

def load_config():
    """Load V75 configuration"""
    with open('config/config_v75_only.yaml', 'r') as f:
        config = yaml.safe_load(f)
    return config

def load_v75_data():
    """Load V75 M15 data"""
    df = pd.read_csv('data/backtest/Volatility_75_Index_M15.csv')
    df['time'] = pd.to_datetime(df['time'])
    df = df.sort_values('time').reset_index(drop=True)
    return df

def resample_to_m5(m15_df):
    """Create M5 data from M15 by interpolation"""
    m5_data = []
    
    for i in range(len(m15_df)):
        row = m15_df.iloc[i]
        
        # Original M15 candle
        m5_data.append({
            'time': row['time'],
            'open': row['open'],
            'high': row['high'],
            'low': row['low'],
            'close': row['close'],
            'tick_volume': row.get('tick_volume', 0)
        })
        
        # Create 2 interpolated M5 candles
        if i < len(m15_df) - 1:
            next_row = m15_df.iloc[i + 1]
            
            # M5 candle 1 (5 min after)
            m5_data.append({
                'time': row['time'] + timedelta(minutes=5),
                'open': row['close'],
                'high': (row['high'] + next_row['high']) / 2,
                'low': (row['low'] + next_row['low']) / 2,
                'close': (row['close'] + next_row['open']) / 2,
                'tick_volume': row.get('tick_volume', 0) / 3
            })
            
            # M5 candle 2 (10 min after)
            m5_data.append({
                'time': row['time'] + timedelta(minutes=10),
                'open': (row['close'] + next_row['open']) / 2,
                'high': (row['high'] + next_row['high']) / 2,
                'low': (row['low'] + next_row['low']) / 2,
                'close': next_row['open'],
                'tick_volume': row.get('tick_volume', 0) / 3
            })
    
    return pd.DataFrame(m5_data)

def simulate_trade(entry_price, direction, sl, tp1, tp2, future_data, atr):
    """Simulate trade execution"""
    risk = abs(entry_price - sl)
    
    for i, row in future_data.iterrows():
        # Check SL hit
        if direction == 'LONG':
            if row['low'] <= sl:
                return -risk, 'SL', i, sl
            # Check TP1
            if row['high'] >= tp1:
                return tp1 - entry_price, 'TP1', i, tp1
        else:  # SHORT
            if row['high'] >= sl:
                return -risk, 'SL', i, sl
            # Check TP1
            if row['low'] <= tp1:
                return entry_price - tp1, 'TP1', i, tp1
    
    # Time exit after 15 candles
    if len(future_data) >= 15:
        exit_price = future_data.iloc[14]['close']
        pnl = (exit_price - entry_price) if direction == 'LONG' else (entry_price - exit_price)
        return pnl, 'TIME', 14, exit_price
    
    return 0, 'NO_EXIT', len(future_data), entry_price

def run_backtest():
    """Run V75 backtest for Jan-Mar 2026"""
    print("=" * 80)
    print("V75 BACKTEST: JANUARY - MARCH 2026")
    print("=" * 80)
    
    # Load config and data
    config = load_config()
    v75_config = config['mt5']['symbols']['Volatility 75 Index']
    confidence_config = config['confidence']
    
    print(f"\n📊 Loading V75 data...")
    m15_df = load_v75_data()
    
    # Filter for Jan-Mar 2026
    start_date = pd.Timestamp('2026-01-01')
    end_date = pd.Timestamp('2026-03-31 23:59:59')
    m15_df = m15_df[(m15_df['time'] >= start_date) & (m15_df['time'] <= end_date)]
    
    print(f"✓ Loaded {len(m15_df)} M15 candles")
    print(f"✓ Period: {m15_df['time'].min()} to {m15_df['time'].max()}")
    
    # Create M5 data
    print(f"\n📊 Creating M5 data...")
    m5_df = resample_to_m5(m15_df)
    print(f"✓ Created {len(m5_df)} M5 candles")
    
    # Initialize strategy
    logger = SimpleLogger()
    strategy = V75Strategy(v75_config, confidence_config, logger)
    
    # Backtest parameters
    initial_balance = 50.0
    balance = initial_balance
    risk_per_trade = 2.0
    max_trades_per_day = 3
    daily_loss_limit = 8.0
    
    trades = []
    daily_trades = {}
    daily_loss = {}
    
    print(f"\n⚙️ Backtest Settings:")
    print(f"  Initial Balance: ${initial_balance}")
    print(f"  Risk Per Trade: ${risk_per_trade}")
    print(f"  Max Trades/Day: {max_trades_per_day}")
    print(f"  Daily Loss Limit: ${daily_loss_limit}")
    
    print(f"\n🔍 Scanning for signals...")
    print("=" * 80)
    
    # Scan every 30 M5 candles (every 2.5 hours)
    sample_rate = 30
    
    for i in range(100, len(m5_df) - 20, sample_rate):
        current_time = m5_df.iloc[i]['time']
        current_date = current_time.date()
        
        # Check daily limits
        trades_today = daily_trades.get(current_date, 0)
        loss_today = daily_loss.get(current_date, 0)
        
        if trades_today >= max_trades_per_day:
            continue
        if loss_today <= -daily_loss_limit:
            continue
        
        # Get regime (M15) and entry (M5) data
        m15_idx = int(i / 3)  # Approximate M15 index
        if m15_idx >= len(m15_df) - 5:
            continue
        
        regime_data = m15_df.iloc[max(0, m15_idx-50):m15_idx+1].copy()
        entry_data = m5_df.iloc[max(0, i-50):i+1].copy()
        
        # Analyze
        signal_type, direction, score, details = strategy.analyze(
            regime_data, entry_data, 'Volatility 75 Index'
        )
        
        if signal_type is None:
            continue
        
        # Entry
        entry_price = entry_data.iloc[-1]['close']
        atr = details['atr']
        
        sl, tp1, tp2 = strategy.calculate_levels(direction, entry_price, atr)
        
        # Simulate trade
        future_data = m5_df.iloc[i+1:i+21]
        pnl, exit_reason, exit_idx, exit_price = simulate_trade(
            entry_price, direction, sl, tp1, tp2, future_data, atr
        )
        
        # Calculate R-multiple
        risk = abs(entry_price - sl)
        r_multiple = pnl / risk if risk > 0 else 0
        
        # Update balance
        balance += pnl
        
        # Track daily stats
        daily_trades[current_date] = trades_today + 1
        daily_loss[current_date] = loss_today + pnl
        
        # Record trade
        exit_time = m5_df.iloc[i + exit_idx]['time'] if exit_idx < len(future_data) else current_time
        
        trade = {
            'entry_time': current_time,
            'exit_time': exit_time,
            'direction': direction,
            'signal_type': signal_type,
            'score': score,
            'entry_price': entry_price,
            'exit_price': exit_price,
            'sl': sl,
            'tp1': tp1,
            'atr': atr,
            'pnl': pnl,
            'r_multiple': r_multiple,
            'exit_reason': exit_reason,
            'balance': balance,
            'rules': details['rules_passed']
        }
        trades.append(trade)
        
        # Print trade
        result_color = '✓' if pnl > 0 else '✗'
        print(f"{result_color} {current_time.strftime('%Y-%m-%d %H:%M')} | "
              f"{direction:5} | Score:{score} | Entry:{entry_price:8.2f} | "
              f"Exit:{exit_price:8.2f} | PnL:{pnl:+7.2f} | R:{r_multiple:+.2f} | "
              f"{exit_reason:6} | Bal:${balance:.2f}")
    
    # Results
    print("\n" + "=" * 80)
    print("BACKTEST RESULTS")
    print("=" * 80)
    
    if len(trades) == 0:
        print("\n❌ No trades executed!")
        return
    
    df_trades = pd.DataFrame(trades)
    
    wins = df_trades[df_trades['pnl'] > 0]
    losses = df_trades[df_trades['pnl'] <= 0]
    
    total_pnl = df_trades['pnl'].sum()
    win_rate = len(wins) / len(df_trades) * 100
    
    avg_win = wins['pnl'].mean() if len(wins) > 0 else 0
    avg_loss = losses['pnl'].mean() if len(losses) > 0 else 0
    
    total_wins = wins['pnl'].sum() if len(wins) > 0 else 0
    total_losses = abs(losses['pnl'].sum()) if len(losses) > 0 else 0
    profit_factor = total_wins / total_losses if total_losses > 0 else 0
    
    avg_r = df_trades['r_multiple'].mean()
    
    print(f"\n📊 Overall Performance:")
    print(f"  Period: Jan 1 - Mar 31, 2026 (90 days)")
    print(f"  Total Trades: {len(df_trades)}")
    print(f"  Wins: {len(wins)} | Losses: {len(losses)}")
    print(f"  Win Rate: {win_rate:.1f}%")
    print(f"  ")
    print(f"  Starting Balance: ${initial_balance:.2f}")
    print(f"  Final Balance: ${balance:.2f}")
    print(f"  Total P&L: ${total_pnl:+.2f}")
    print(f"  ROI: {(total_pnl/initial_balance*100):+.1f}%")
    print(f"  ")
    print(f"  Profit Factor: {profit_factor:.2f}")
    print(f"  Avg Win: ${avg_win:.2f}")
    print(f"  Avg Loss: ${avg_loss:.2f}")
    print(f"  Avg R-Multiple: {avg_r:.2f}")
    
    # Monthly breakdown
    print(f"\n📅 Monthly Breakdown:")
    df_trades['month'] = pd.to_datetime(df_trades['entry_time']).dt.to_period('M')
    for month, group in df_trades.groupby('month'):
        month_pnl = group['pnl'].sum()
        month_wins = len(group[group['pnl'] > 0])
        month_wr = month_wins / len(group) * 100
        print(f"  {month}: {len(group)} trades | WR:{month_wr:.1f}% | P&L:${month_pnl:+.2f}")
    
    # Exit reasons
    print(f"\n🚪 Exit Reasons:")
    for reason, count in df_trades['exit_reason'].value_counts().items():
        pct = count / len(df_trades) * 100
        print(f"  {reason}: {count} ({pct:.1f}%)")
    
    # Signal types
    print(f"\n🎯 Signal Types:")
    for sig_type, group in df_trades.groupby('signal_type'):
        sig_pnl = group['pnl'].sum()
        sig_wr = len(group[group['pnl'] > 0]) / len(group) * 100
        print(f"  {sig_type}: {len(group)} trades | WR:{sig_wr:.1f}% | P&L:${sig_pnl:+.2f}")
    
    # Best/Worst trades
    print(f"\n🏆 Best Trade:")
    best = df_trades.loc[df_trades['pnl'].idxmax()]
    print(f"  {best['entry_time'].strftime('%Y-%m-%d %H:%M')} | {best['direction']} | "
          f"Entry:{best['entry_price']:.2f} | Exit:{best['exit_price']:.2f} | "
          f"P&L:${best['pnl']:+.2f} | R:{best['r_multiple']:+.2f}")
    
    print(f"\n💔 Worst Trade:")
    worst = df_trades.loc[df_trades['pnl'].idxmin()]
    print(f"  {worst['entry_time'].strftime('%Y-%m-%d %H:%M')} | {worst['direction']} | "
          f"Entry:{worst['entry_price']:.2f} | Exit:{worst['exit_price']:.2f} | "
          f"P&L:${worst['pnl']:+.2f} | R:{worst['r_multiple']:+.2f}")
    
    # Save detailed results
    output_file = 'V75_BACKTEST_JAN_MAR_2026.csv'
    df_trades.to_csv(output_file, index=False)
    print(f"\n💾 Detailed results saved to: {output_file}")
    
    print("\n" + "=" * 80)

if __name__ == '__main__':
    run_backtest()
