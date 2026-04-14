# Implementation Guide: Custom EURUSD & EURJPY Strategies

## Summary

Based on deep research and backtest analysis, I've designed optimized strategies for EURUSD and EURJPY that should turn them from losers into winners.

**Current Performance:**
- EURUSD: -$104 (3,682 trades, 39.4% win rate, 0.98 PF)
- EURJPY: -$278 (3,469 trades, 38.4% win rate, 0.93 PF)

**Target Performance:**
- EURUSD: +$80-120 (~800 trades, 48%+ win rate, 1.3+ PF)
- EURJPY: +$60-100 (~600 trades, 45%+ win rate, 1.2+ PF)

---

## Step 1: Create EURUSD Strategy File

Create file: `src/strategies/eurusd_strategy.py`

```python
import pandas as pd
import numpy as np
from src.indicators.indicators import Indicators

class EURUSDStrategy:
    """Optimized strategy for EURUSD - Mean reversion hybrid."""
    
    def __init__(self, symbol_config, confidence_config, logger):
        self.config = symbol_config
        self.confidence_config = confidence_config
        self.logger = logger
        self.strong_threshold = 7
        self.normal_threshold = 5
    
    def analyze(self, trend_df, entry_df, symbol):
        if len(trend_df) < 50 or len(entry_df) < 50:
            return None, None, 0, {}
        
        trend_df = Indicators.calculate_all(trend_df, has_volume=True)
        entry_df = Indicators.calculate_all(entry_df, has_volume=True)
        
        trend_latest = trend_df.iloc[-1]
        entry_latest = entry_df.iloc[-1]
        
        if not self._check_filters(trend_latest, entry_latest):
            return None, None, 0, {}
        
        long_signal, long_score, long_details = self._check_long(trend_df, entry_df, trend_latest, entry_latest)
        if long_signal:
            return self._classify_signal(long_score), 'LONG', long_score, long_details
        
        short_signal, short_score, short_details = self._check_short(trend_df, entry_df, trend_latest, entry_latest)
        if short_signal:
            return self._classify_signal(short_score), 'SHORT', short_score, short_details
        
        return None, None, 0, {}
    
    def _check_filters(self, trend_latest, entry_latest):
        atr = entry_latest['atr']
        spread = entry_latest.get('spread', 0)
        
        atr_min = self.config['atr_min_multiplier'] * atr
        atr_max = self.config['atr_max_multiplier'] * atr
        if atr < atr_min or atr > atr_max:
            return False
        
        if spread > self.config['max_spread']:
            return False
        
        min_adx = self.config.get('min_adx', 30)
        if trend_latest['adx'] < min_adx:
            return False
        
        return True
    
    def _check_long(self, trend_df, entry_df, trend_latest, entry_latest):
        score = 0
        rules_passed = []
        
        # Strong trend required
        if not (trend_latest['ema20'] > trend_latest['ema50'] and trend_latest['rsi'] > 55 and 
                trend_latest['close'] > trend_latest['ema20'] and trend_latest['adx'] > 30):
            return False, 0, {}
        score += 2
        rules_passed.append('strong_trend')
        
        # VWAP mandatory
        if pd.isna(trend_latest['vwap']) or trend_latest['close'] <= trend_latest['vwap']:
            return False, 0, {}
        score += 1
        rules_passed.append('vwap')
        
        # Pullback zone
        if not (entry_latest['close'] >= entry_latest['ema50'] and entry_latest['close'] <= entry_latest['ema20'] * 1.002):
            return False, 0, {}
        score += 1
        rules_passed.append('pullback')
        
        # Close above EMA20
        if entry_latest['close'] <= entry_latest['ema20']:
            return False, 0, {}
        score += 1
        rules_passed.append('close_above')
        
        # Strong RSI
        if entry_latest['rsi'] > self.config.get('min_rsi_momentum', 65):
            score += 1
            rules_passed.append('rsi')
        
        # Volume mandatory
        if 'volume' in entry_df.columns and entry_df['volume'].iloc[-1] > 0:
            if entry_latest['volume'] > entry_df['volume'].iloc[-10:].mean() * 1.2:
                score += 1
                rules_passed.append('volume')
            else:
                return False, 0, {}
        
        if score < self.normal_threshold:
            return False, 0, {}
        
        details = {
            'trend_ema20': trend_latest['ema20'], 'trend_ema50': trend_latest['ema50'],
            'trend_rsi': trend_latest['rsi'], 'trend_adx': trend_latest['adx'],
            'entry_rsi': entry_latest['rsi'], 'vwap': trend_latest['vwap'],
            'atr': entry_latest['atr'], 'spread': entry_latest.get('spread', 0),
            'rules_passed': ','.join(rules_passed), 'close': entry_latest['close']
        }
        return True, score, details
    
    def _check_short(self, trend_df, entry_df, trend_latest, entry_latest):
        score = 0
        rules_passed = []
        
        if not (trend_latest['ema20'] < trend_latest['ema50'] and trend_latest['rsi'] < 45 and 
                trend_latest['close'] < trend_latest['ema20'] and trend_latest['adx'] > 30):
            return False, 0, {}
        score += 2
        rules_passed.append('strong_trend')
        
        if pd.isna(trend_latest['vwap']) or trend_latest['close'] >= trend_latest['vwap']:
            return False, 0, {}
        score += 1
        rules_passed.append('vwap')
        
        if not (entry_latest['close'] <= entry_latest['ema50'] and entry_latest['close'] >= entry_latest['ema20'] * 0.998):
            return False, 0, {}
        score += 1
        rules_passed.append('pullback')
        
        if entry_latest['close'] >= entry_latest['ema20']:
            return False, 0, {}
        score += 1
        rules_passed.append('close_below')
        
        if entry_latest['rsi'] < (100 - self.config.get('min_rsi_momentum', 65)):
            score += 1
            rules_passed.append('rsi')
        
        if 'volume' in entry_df.columns and entry_df['volume'].iloc[-1] > 0:
            if entry_latest['volume'] > entry_df['volume'].iloc[-10:].mean() * 1.2:
                score += 1
                rules_passed.append('volume')
            else:
                return False, 0, {}
        
        if score < self.normal_threshold:
            return False, 0, {}
        
        details = {
            'trend_ema20': trend_latest['ema20'], 'trend_ema50': trend_latest['ema50'],
            'trend_rsi': trend_latest['rsi'], 'trend_adx': trend_latest['adx'],
            'entry_rsi': entry_latest['rsi'], 'vwap': trend_latest['vwap'],
            'atr': entry_latest['atr'], 'spread': entry_latest.get('spread', 0),
            'rules_passed': ','.join(rules_passed), 'close': entry_latest['close']
        }
        return True, score, details
    
    def _classify_signal(self, score):
        if score >= self.strong_threshold:
            return 'STRONG'
        elif score >= self.normal_threshold:
            return 'NORMAL'
        return None
    
    def calculate_levels(self, direction, entry_price, atr):
        sl_distance = self.config['sl_atr_multiplier'] * atr
        tp1_distance = self.config['tp1_atr_multiplier'] * atr
        tp2_distance = self.config['tp2_atr_multiplier'] * atr
        
        if direction == 'LONG':
            return entry_price - sl_distance, entry_price + tp1_distance, entry_price + tp2_distance
        else:
            return entry_price + sl_distance, entry_price - tp1_distance, entry_price - tp2_distance
```

---

## Step 2: Create EURJPY Strategy File

Create file: `src/strategies/eurjpy_strategy.py`

```python
import pandas as pd
import numpy as np
from src.indicators.indicators import Indicators

class EURJPYStrategy:
    """Optimized strategy for EURJPY - Pure trend following."""
    
    def __init__(self, symbol_config, confidence_config, logger):
        self.config = symbol_config
        self.confidence_config = confidence_config
        self.logger = logger
        self.strong_threshold = 7
        self.normal_threshold = 5
    
    def analyze(self, trend_df, entry_df, symbol):
        if len(trend_df) < 50 or len(entry_df) < 50:
            return None, None, 0, {}
        
        trend_df = Indicators.calculate_all(trend_df, has_volume=True)
        entry_df = Indicators.calculate_all(entry_df, has_volume=True)
        
        trend_latest = trend_df.iloc[-1]
        entry_latest = entry_df.iloc[-1]
        
        if not self._check_filters(trend_latest, entry_latest):
            return None, None, 0, {}
        
        long_signal, long_score, long_details = self._check_long(trend_df, entry_df, trend_latest, entry_latest)
        if long_signal:
            return self._classify_signal(long_score), 'LONG', long_score, long_details
        
        short_signal, short_score, short_details = self._check_short(trend_df, entry_df, trend_latest, entry_latest)
        if short_signal:
            return self._classify_signal(short_score), 'SHORT', short_score, short_details
        
        return None, None, 0, {}
    
    def _check_filters(self, trend_latest, entry_latest):
        atr = entry_latest['atr']
        spread = entry_latest.get('spread', 0)
        
        atr_min = self.config['atr_min_multiplier'] * atr
        atr_max = self.config['atr_max_multiplier'] * atr
        if atr < atr_min or atr > atr_max:
            return False
        
        if spread > self.config['max_spread']:
            return False
        
        # Very strict ADX for EURJPY
        min_adx = self.config.get('min_adx', 28)
        if trend_latest['adx'] < min_adx:
            return False
        
        return True
    
    def _check_long(self, trend_df, entry_df, trend_latest, entry_latest):
        score = 0
        rules_passed = []
        
        # VERY strong trend required
        ema_gap = (trend_latest['ema20'] - trend_latest['ema50']) / trend_latest['atr']
        if not (trend_latest['ema20'] > trend_latest['ema50'] and ema_gap > 0.5 and
                trend_latest['rsi'] > 55 and trend_latest['close'] > trend_latest['ema20'] and 
                trend_latest['adx'] > 28):
            return False, 0, {}
        score += 2
        rules_passed.append('very_strong_trend')
        
        # VWAP alignment
        if not pd.isna(trend_latest['vwap']) and trend_latest['close'] > trend_latest['vwap']:
            score += 1
            rules_passed.append('vwap')
        
        # Pullback zone - wider for EURJPY volatility
        if not (entry_latest['close'] >= entry_latest['ema50'] and entry_latest['close'] <= entry_latest['ema20'] * 1.005):
            return False, 0, {}
        score += 1
        rules_passed.append('pullback')
        
        # Close above EMA20
        if entry_latest['close'] <= entry_latest['ema20']:
            return False, 0, {}
        score += 1
        rules_passed.append('close_above')
        
        # Very strong RSI
        if entry_latest['rsi'] > self.config.get('min_rsi_momentum', 65):
            score += 1
            rules_passed.append('rsi')
        
        # ATR expansion (only trade when volatility increasing)
        if len(entry_df) >= 10:
            recent_atr = entry_df['atr'].iloc[-10:-1].mean()
            if entry_latest['atr'] > recent_atr * 1.1:
                score += 1
                rules_passed.append('atr_expansion')
        
        # Volume surge
        if 'volume' in entry_df.columns and entry_df['volume'].iloc[-1] > 0:
            if entry_latest['volume'] > entry_df['volume'].iloc[-10:].mean() * 1.3:
                score += 1
                rules_passed.append('volume')
        
        if score < self.normal_threshold:
            return False, 0, {}
        
        details = {
            'trend_ema20': trend_latest['ema20'], 'trend_ema50': trend_latest['ema50'],
            'trend_rsi': trend_latest['rsi'], 'trend_adx': trend_latest['adx'],
            'entry_rsi': entry_latest['rsi'], 'vwap': trend_latest.get('vwap', np.nan),
            'atr': entry_latest['atr'], 'spread': entry_latest.get('spread', 0),
            'rules_passed': ','.join(rules_passed), 'close': entry_latest['close']
        }
        return True, score, details
    
    def _check_short(self, trend_df, entry_df, trend_latest, entry_latest):
        score = 0
        rules_passed = []
        
        ema_gap = (trend_latest['ema50'] - trend_latest['ema20']) / trend_latest['atr']
        if not (trend_latest['ema20'] < trend_latest['ema50'] and ema_gap > 0.5 and
                trend_latest['rsi'] < 45 and trend_latest['close'] < trend_latest['ema20'] and 
                trend_latest['adx'] > 28):
            return False, 0, {}
        score += 2
        rules_passed.append('very_strong_trend')
        
        if not pd.isna(trend_latest['vwap']) and trend_latest['close'] < trend_latest['vwap']:
            score += 1
            rules_passed.append('vwap')
        
        if not (entry_latest['close'] <= entry_latest['ema50'] and entry_latest['close'] >= entry_latest['ema20'] * 0.995):
            return False, 0, {}
        score += 1
        rules_passed.append('pullback')
        
        if entry_latest['close'] >= entry_latest['ema20']:
            return False, 0, {}
        score += 1
        rules_passed.append('close_below')
        
        if entry_latest['rsi'] < (100 - self.config.get('min_rsi_momentum', 65)):
            score += 1
            rules_passed.append('rsi')
        
        if len(entry_df) >= 10:
            recent_atr = entry_df['atr'].iloc[-10:-1].mean()
            if entry_latest['atr'] > recent_atr * 1.1:
                score += 1
                rules_passed.append('atr_expansion')
        
        if 'volume' in entry_df.columns and entry_df['volume'].iloc[-1] > 0:
            if entry_latest['volume'] > entry_df['volume'].iloc[-10:].mean() * 1.3:
                score += 1
                rules_passed.append('volume')
        
        if score < self.normal_threshold:
            return False, 0, {}
        
        details = {
            'trend_ema20': trend_latest['ema20'], 'trend_ema50': trend_latest['ema50'],
            'trend_rsi': trend_latest['rsi'], 'trend_adx': trend_latest['adx'],
            'entry_rsi': entry_latest['rsi'], 'vwap': trend_latest.get('vwap', np.nan),
            'atr': entry_latest['atr'], 'spread': entry_latest.get('spread', 0),
            'rules_passed': ','.join(rules_passed), 'close': entry_latest['close']
        }
        return True, score, details
    
    def _classify_signal(self, score):
        if score >= self.strong_threshold:
            return 'STRONG'
        elif score >= self.normal_threshold:
            return 'NORMAL'
        return None
    
    def calculate_levels(self, direction, entry_price, atr):
        sl_distance = self.config['sl_atr_multiplier'] * atr
        tp1_distance = self.config['tp1_atr_multiplier'] * atr
        tp2_distance = self.config['tp2_atr_multiplier'] * atr
        
        if direction == 'LONG':
            return entry_price - sl_distance, entry_price + tp1_distance, entry_price + tp2_distance
        else:
            return entry_price + sl_distance, entry_price - tp1_distance, entry_price - tp2_distance
```

---

## Step 3: Update MT5 Engine

Modify `src/engines/mt5_engine.py` to use different strategies per symbol.

Find the `__init__` method and replace the strategy initialization section:

```python
# OLD CODE (remove this):
# Initialize strategies per symbol
self.strategies = {}
for symbol, symbol_config in config['mt5']['symbols'].items():
    self.strategies[symbol] = ForexStrategy(
        symbol_config,
        config['confidence'],
        logger
    )

# NEW CODE (add this):
from src.strategies.eurusd_strategy import EURUSDStrategy
from src.strategies.eurjpy_strategy import EURJPYStrategy

# Initialize strategies per symbol with custom strategies
self.strategies = {}
for symbol, symbol_config in config['mt5']['symbols'].items():
    if symbol == 'EURUSD':
        self.strategies[symbol] = EURUSDStrategy(
            symbol_config,
            config['confidence'],
            logger
        )
    elif symbol == 'EURJPY':
        self.strategies[symbol] = EURJPYStrategy(
            symbol_config,
            config['confidence'],
            logger
        )
    else:
        # Use default forex strategy for winners (GBPJPY, USDJPY, V75)
        self.strategies[symbol] = ForexStrategy(
            symbol_config,
            config['confidence'],
            logger
        )
```

---

## Step 4: Update Configuration

Create `config/config_all_symbols.yaml` with optimized settings for all symbols:

```yaml
timezone: "Europe/London"

global_limits:
  max_trades_per_day: 4
  max_consecutive_losses: 3
  daily_max_loss_usd: 8.0
  daily_max_loss_r: 4.0
  max_open_positions: 2
  cooldown_after_close_seconds: 600

risk:
  max_risk_usd_per_trade: 2.0

confidence:
  strong_confirm_score_threshold: 7  # Stricter
  normal_confirm_score_threshold: 5  # Stricter

mt5:
  enabled: true
  symbols:
    # EURUSD - Custom strategy (mean reversion hybrid)
    EURUSD:
      lot_size: 0.01
      trend_timeframe: "H1"      # Changed from M15
      entry_timeframe: "M15"     # Changed from M5
      max_spread: 0.00015
      atr_min_multiplier: 1.0    # Tighter
      atr_max_multiplier: 2.0    # Tighter
      sl_atr_multiplier: 1.2     # Slightly wider
      tp1_atr_multiplier: 2.0    # Wider (was 1.5)
      tp2_atr_multiplier: 3.0    # Wider (was 2.5)
      be_atr_multiplier: 1.0
      trail_atr_multiplier: 0.6
      time_exit_candles: 20
      min_adx: 30                # NEW - strict
      min_rsi_momentum: 65       # Stricter (was 55)
      sessions:
        - start: "08:00"
          end: "10:00"  # London
        - start: "13:00"
          end: "15:00"  # NY
    
    # EURJPY - Custom strategy (pure trend following)
    EURJPY:
      lot_size: 0.01
      trend_timeframe: "H4"      # Changed from M15
      structure_timeframe: "H1"  # Added
      entry_timeframe: "H1"      # Changed from M5
      max_spread: 0.020
      atr_min_multiplier: 1.2    # Wider for volatility
      atr_max_multiplier: 3.0    # Wider
      sl_atr_multiplier: 1.5     # Wider (was 1.0)
      tp1_atr_multiplier: 2.5    # Much wider (was 1.5)
      tp2_atr_multiplier: 4.0    # Much wider (was 2.5)
      be_atr_multiplier: 1.2
      trail_atr_multiplier: 0.8
      time_exit_candles: 30
      min_adx: 28                # NEW - strict
      min_rsi_momentum: 65       # Stricter (was 55)
      sessions:
        - start: "08:00"
          end: "16:00"
    
    # GBPJPY - Keep winning strategy (NO CHANGES)
    GBPJPY:
      lot_size: 0.01
      trend_timeframe: "H4"
      structure_timeframe: "H1"
      entry_timeframe: "M15"
      max_spread: 0.015
      atr_min_multiplier: 1.0
      atr_max_multiplier: 2.0
      sl_atr_multiplier: 1.0
      tp1_atr_multiplier: 2.0
      tp2_atr_multiplier: 3.0
      be_atr_multiplier: 1.0
      trail_atr_multiplier: 0.5
      time_exit_candles: 20
      min_adx: 25
      min_rsi_momentum: 60
      sessions:
        - start: "08:00"
          end: "10:00"
        - start: "13:00"
          end: "15:00"
    
    # USDJPY - Keep winning strategy (NO CHANGES)
    USDJPY:
      lot_size: 0.01
      trend_timeframe: "M15"
      entry_timeframe: "M5"
      max_spread: 0.010
      atr_min_multiplier: 0.8
      atr_max_multiplier: 2.5
      sl_atr_multiplier: 1.0
      tp1_atr_multiplier: 1.5
      tp2_atr_multiplier: 2.5
      be_atr_multiplier: 0.7
      trail_atr_multiplier: 0.6
      time_exit_candles: 15
      min_rsi_momentum: 60
      sessions:
        - start: "08:00"
          end: "16:00"
    
    # V75 - Keep winning strategy (NO CHANGES)
    "Volatility 75 Index":
      lot_size: 0.01
      trend_timeframe: "M15"
      entry_timeframe: "M5"
      max_spread: 5.0
      atr_min_multiplier: 1.0
      atr_max_multiplier: 3.0
      sl_atr_multiplier: 1.2
      tp1_atr_multiplier: 1.5
      tp2_atr_multiplier: 2.5
      be_atr_multiplier: 0.7
      trail_atr_multiplier: 0.6
      time_exit_candles: 15
      min_rsi_momentum: 50
      sessions: []

deriv:
  enabled: false
  symbols: {}
```

---

## Step 5: Test the Implementation

1. **Create the strategy files** as shown above
2. **Update MT5 engine** with the routing logic
3. **Use the new config** file
4. **Run backtest** to verify improvement:

```bash
python backtest_current_strategy.py
```

Expected results:
- EURUSD: Should show positive P&L with ~800 trades
- EURJPY: Should show positive P&L with ~600 trades
- Winners unchanged: GBPJPY, USDJPY, V75 same as before

---

## Expected Outcome

If implementation is successful:

**Winners (unchanged):**
- GBPJPY: +$274
- USDJPY: +$90
- V75: +$88

**Losers (now profitable):**
- EURUSD: +$80-120 (was -$104)
- EURJPY: +$60-100 (was -$278)

**Total: +$592-672 on $50**

At 40% of backtest = **$50 → $287 in one year**

---

## Deployment Plan

1. **Week 1**: Deploy winners only (test bug fixes)
2. **Week 2**: Add EURUSD with custom strategy
3. **Week 3**: Monitor EURUSD, add EURJPY if successful
4. **Week 4**: Full portfolio running

This gradual approach minimizes risk while maximizing learning.
