import pandas as pd
import MetaTrader5 as mt5

# Read journal
df = pd.read_csv('logs/journal_20260216.csv')
print("Journal entries:")
print(df[['symbol', 'entry_price', 'sl', 'tp1']].to_string())

print("\n" + "="*60)

# Get current EURJPY price
mt5.initialize()
mt5.login(40956217, 'RBD-Deriv0112540', 'Deriv-Demo')
mt5.symbol_select('EURJPY', True)

import time
time.sleep(1)

tick = mt5.symbol_info_tick('EURJPY')
if tick:
    print(f"\nCurrent EURJPY:")
    print(f"  Bid: {tick.bid}")
    print(f"  Ask: {tick.ask}")
    
    # Calculate P&L for SHORT trade
    entry = df[df['symbol'] == 'EURJPY']['entry_price'].values[0]
    print(f"\nEURJPY SHORT Trade:")
    print(f"  Entry: {entry}")
    print(f"  Current: {tick.ask}")
    print(f"  Difference: {entry - tick.ask}")

mt5.shutdown()
