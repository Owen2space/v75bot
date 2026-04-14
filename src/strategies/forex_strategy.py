import pandas as pd
import numpy as np
from src.indicators.indicators import Indicators

class ForexStrategy:
    """Trend pullback scalping strategy for MT5 Forex/CFD."""
    
    def __init__(self, symbol_config, confidence_config, logger):
        self.config = symbol_config
        self.confidence_config = confidence_config
        self.logger = logger
        
        # Thresholds
        self.strong_threshold = confidence_config['strong_confirm_score_threshold']
        self.normal_threshold = confidence_config['normal_confirm_score_threshold']
    
    def analyze(self, trend_df, entry_df, symbol):
        """
        Analyze symbol for entry signals.
        Returns: (signal_type, direction, confidence_score, details) or (None, None, 0, {})
        """
        if len(trend_df) < 50 or len(entry_df) < 50:
            return None, None, 0, {}
        
        # Calculate indicators
        trend_df = Indicators.calculate_all(trend_df, has_volume=True)
        entry_df = Indicators.calculate_all(entry_df, has_volume=True)
        
        # Get latest values
        trend_latest = trend_df.iloc[-1]
        entry_latest = entry_df.iloc[-1]
        entry_prev = entry_df.iloc[-2]
        
        # Check filters first (hard pass/fail)
        if not self._check_filters(entry_latest, symbol):
            return None, None, 0, {}
        
        # Check LONG setup
        long_signal, long_score, long_details = self._check_long(trend_df, entry_df, trend_latest, entry_latest, entry_prev)
        if long_signal:
            return self._classify_signal(long_score), 'LONG', long_score, long_details
        
        # Check SHORT setup
        short_signal, short_score, short_details = self._check_short(trend_df, entry_df, trend_latest, entry_latest, entry_prev)
        if short_signal:
            return self._classify_signal(short_score), 'SHORT', short_score, short_details
        
        return None, None, 0, {}
    
    def _check_filters(self, entry_latest, symbol):
        """Hard filters that must pass."""
        atr = entry_latest['atr']
        spread = entry_latest.get('spread', 0)
        
        # ATR filter
        atr_min = self.config['atr_min_multiplier'] * atr
        atr_max = self.config['atr_max_multiplier'] * atr
        if atr < atr_min or atr > atr_max:
            return False
        
        # Spread filter
        if spread > self.config['max_spread']:
            return False
        
        return True
    
    def _check_long(self, trend_df, entry_df, trend_latest, entry_latest, entry_prev):
        """Check LONG entry conditions and score confidence."""
        score = 0
        details = {}
        rules_passed = []
        
        # 1. Trend alignment (M15) - STRONGER
        trend_aligned = (trend_latest['ema20'] > trend_latest['ema50'] and 
                        trend_latest['rsi'] > 52 and  # Stricter
                        trend_latest['close'] > trend_latest['ema20'])
        if not trend_aligned:
            return False, 0, {}
        score += 1
        rules_passed.append('trend_aligned')
        
        # 2. Price above VWAP (if available)
        vwap_aligned = False
        if not pd.isna(trend_latest['vwap']):
            vwap_aligned = trend_latest['close'] > trend_latest['vwap']
            if vwap_aligned:
                score += 1
                rules_passed.append('vwap_aligned')
        
        # 3. Pullback into EMA zone (tighter)
        in_ema_zone = (entry_latest['close'] >= entry_latest['ema50'] and 
                      entry_latest['close'] <= entry_latest['ema20'] * 1.001)
        if not in_ema_zone:
            return False, 0, {}
        rules_passed.append('pullback_zone')
        
        # 4. RSI reclaim (stricter)
        rsi_reclaim = False
        if len(entry_df) >= 5:
            recent_rsi = entry_df['rsi'].iloc[-5:]
            if recent_rsi.min() < 42 and entry_latest['rsi'] > 52:  # Stricter
                rsi_reclaim = True
                score += 1
                rules_passed.append('rsi_reclaim')
        
        # 5. Candle closes above EMA20
        closes_above_ema20 = entry_latest['close'] > entry_latest['ema20']
        if not closes_above_ema20:
            return False, 0, {}
        rules_passed.append('close_above_ema20')
        
        # 6. EMA20 slope positive (stronger)
        ema20_slope = Indicators.ema_slope(entry_df['ema20'], lookback=3)
        if ema20_slope > entry_latest['atr'] * 0.05:  # Meaningful slope
            score += 1
            rules_passed.append('ema20_slope_positive')
        
        # 7. MOMENTUM CHECK - RSI strength
        min_rsi = self.config.get('min_rsi_momentum', 55)
        if entry_latest['rsi'] > min_rsi:
            score += 1
            rules_passed.append('strong_momentum')
        
        # 8. Volume confirmation (if available)
        if 'volume' in entry_df.columns and entry_df['volume'].iloc[-1] > 0:
            recent_vol = entry_df['volume'].iloc[-5:].mean()
            if entry_latest['volume'] > recent_vol * 1.1:
                score += 1
                rules_passed.append('volume_surge')
        
        # Must have at least normal threshold
        if score < self.normal_threshold:
            return False, 0, {}
        
        details = {
            'trend_ema20': trend_latest['ema20'],
            'trend_ema50': trend_latest['ema50'],
            'trend_rsi': trend_latest['rsi'],
            'entry_ema20': entry_latest['ema20'],
            'entry_ema50': entry_latest['ema50'],
            'entry_rsi': entry_latest['rsi'],
            'vwap': trend_latest.get('vwap', np.nan),
            'atr': entry_latest['atr'],
            'spread': entry_latest.get('spread', 0),
            'rules_passed': ','.join(rules_passed),
            'close': entry_latest['close']
        }
        
        return True, score, details
    
    def _check_short(self, trend_df, entry_df, trend_latest, entry_latest, entry_prev):
        """Check SHORT entry conditions (inverse of LONG)."""
        score = 0
        details = {}
        rules_passed = []
        
        # 1. Trend alignment (M15) - STRONGER
        trend_aligned = (trend_latest['ema20'] < trend_latest['ema50'] and 
                        trend_latest['rsi'] < 48 and  # Stricter
                        trend_latest['close'] < trend_latest['ema20'])
        if not trend_aligned:
            return False, 0, {}
        score += 1
        rules_passed.append('trend_aligned')
        
        # 2. Price below VWAP
        vwap_aligned = False
        if not pd.isna(trend_latest['vwap']):
            vwap_aligned = trend_latest['close'] < trend_latest['vwap']
            if vwap_aligned:
                score += 1
                rules_passed.append('vwap_aligned')
        
        # 3. Pullback into EMA zone (tighter)
        in_ema_zone = (entry_latest['close'] <= entry_latest['ema50'] and 
                      entry_latest['close'] >= entry_latest['ema20'] * 0.999)
        if not in_ema_zone:
            return False, 0, {}
        rules_passed.append('pullback_zone')
        
        # 4. RSI reclaim (stricter)
        rsi_reclaim = False
        if len(entry_df) >= 5:
            recent_rsi = entry_df['rsi'].iloc[-5:]
            if recent_rsi.max() > 58 and entry_latest['rsi'] < 48:  # Stricter
                rsi_reclaim = True
                score += 1
                rules_passed.append('rsi_reclaim')
        
        # 5. Candle closes below EMA20
        closes_below_ema20 = entry_latest['close'] < entry_latest['ema20']
        if not closes_below_ema20:
            return False, 0, {}
        rules_passed.append('close_below_ema20')
        
        # 6. EMA20 slope negative (stronger)
        ema20_slope = Indicators.ema_slope(entry_df['ema20'], lookback=3)
        if ema20_slope < -entry_latest['atr'] * 0.05:  # Meaningful slope
            score += 1
            rules_passed.append('ema20_slope_negative')
        
        # 7. MOMENTUM CHECK - RSI weakness
        min_rsi = self.config.get('min_rsi_momentum', 55)
        if entry_latest['rsi'] < (100 - min_rsi):  # Inverse for SHORT
            score += 1
            rules_passed.append('strong_momentum')
        
        # 8. Volume confirmation
        if 'volume' in entry_df.columns and entry_df['volume'].iloc[-1] > 0:
            recent_vol = entry_df['volume'].iloc[-5:].mean()
            if entry_latest['volume'] > recent_vol * 1.1:
                score += 1
                rules_passed.append('volume_surge')
        
        if score < self.normal_threshold:
            return False, 0, {}
        
        details = {
            'trend_ema20': trend_latest['ema20'],
            'trend_ema50': trend_latest['ema50'],
            'trend_rsi': trend_latest['rsi'],
            'entry_ema20': entry_latest['ema20'],
            'entry_ema50': entry_latest['ema50'],
            'entry_rsi': entry_latest['rsi'],
            'vwap': trend_latest.get('vwap', np.nan),
            'atr': entry_latest['atr'],
            'spread': entry_latest.get('spread', 0),
            'rules_passed': ','.join(rules_passed),
            'close': entry_latest['close']
        }
        
        return True, score, details
    
    def _classify_signal(self, score):
        """Classify signal strength based on score."""
        if score >= self.strong_threshold:
            return 'STRONG'
        elif score >= self.normal_threshold:
            return 'NORMAL'
        return None
    
    def calculate_levels(self, direction, entry_price, atr):
        """Calculate SL and TP levels."""
        sl_distance = self.config['sl_atr_multiplier'] * atr
        tp1_distance = self.config['tp1_atr_multiplier'] * atr
        tp2_distance = self.config['tp2_atr_multiplier'] * atr
        
        if direction == 'LONG':
            sl = entry_price - sl_distance
            tp1 = entry_price + tp1_distance
            tp2 = entry_price + tp2_distance
        else:  # SHORT
            sl = entry_price + sl_distance
            tp1 = entry_price - tp1_distance
            tp2 = entry_price - tp2_distance
        
        return sl, tp1, tp2
