import pandas as pd
import numpy as np
from src.indicators.indicators import Indicators

class V75Strategy:
    """Volatility 75 Index strategy for Deriv."""
    
    def __init__(self, symbol_config, confidence_config, logger):
        self.config = symbol_config
        self.confidence_config = confidence_config
        self.logger = logger
        
        self.strong_threshold = confidence_config['strong_confirm_score_threshold']
        self.normal_threshold = confidence_config['normal_confirm_score_threshold']
    
    def analyze(self, regime_df, entry_df, symbol):
        """
        Analyze V75 for entry signals.
        Returns: (signal_type, direction, confidence_score, details) or (None, None, 0, {})
        """
        if len(regime_df) < 50 or len(entry_df) < 50:
            return None, None, 0, {}
        
        # Calculate indicators (no volume for V75)
        regime_df = Indicators.calculate_all(regime_df, has_volume=False)
        entry_df = Indicators.calculate_all(entry_df, has_volume=False)
        
        regime_latest = regime_df.iloc[-1]
        entry_latest = entry_df.iloc[-1]
        
        # Check filters
        if not self._check_filters(entry_df, entry_latest):
            return None, None, 0, {}
        
        # Check LONG
        long_signal, long_score, long_details = self._check_long(regime_df, entry_df, regime_latest, entry_latest)
        if long_signal:
            return self._classify_signal(long_score), 'LONG', long_score, long_details
        
        # Check SHORT
        short_signal, short_score, short_details = self._check_short(regime_df, entry_df, regime_latest, entry_latest)
        if short_signal:
            return self._classify_signal(short_score), 'SHORT', short_score, short_details
        
        return None, None, 0, {}
    
    def _check_filters(self, entry_df, entry_latest):
        """V75-specific filters."""
        atr = entry_latest['atr']
        
        # ATR band filter
        atr_min = self.config['atr_min_multiplier'] * atr
        atr_max = self.config['atr_max_multiplier'] * atr
        if atr < atr_min or atr > atr_max:
            return False
        
        # Spike filter: skip if last candle body > spike_k * ATR
        last_candle = entry_df.iloc[-1]
        body_size = abs(last_candle['close'] - last_candle['open'])
        if body_size > self.config['spike_k'] * atr:
            return False
        
        # Chop filter: check if RSI stuck in range for too long
        if len(entry_df) >= self.config['chop_candles']:
            recent_rsi = entry_df['rsi'].iloc[-self.config['chop_candles']:]
            if (recent_rsi.min() > self.config['chop_rsi_lower'] and 
                recent_rsi.max() < self.config['chop_rsi_upper']):
                # Check if EMAs are flat
                ema20_slope = Indicators.ema_slope(entry_df['ema20'], lookback=self.config['chop_candles'])
                if abs(ema20_slope) < atr * 0.1:
                    return False
        
        return True
    
    def _check_long(self, regime_df, entry_df, regime_latest, entry_latest):
        """Check LONG setup for V75."""
        score = 0
        rules_passed = []
        
        # 1. Regime: EMA20 > EMA50 on M5 (STRONGER)
        regime_aligned = (regime_latest['ema20'] > regime_latest['ema50'] and
                         regime_latest['close'] > regime_latest['ema20'])
        if not regime_aligned:
            return False, 0, {}
        score += 1
        rules_passed.append('regime_aligned')
        
        # 2. EMA20 slope positive on M5 (STRONGER)
        ema20_slope_m5 = Indicators.ema_slope(regime_df['ema20'], lookback=3)
        if ema20_slope_m5 > regime_latest['atr'] * 0.05:
            score += 1
            rules_passed.append('ema20_slope_positive')
        
        # 3. Pullback to EMA20 zone on M1 (tighter)
        in_ema_zone = (entry_latest['close'] >= entry_latest['ema50'] and 
                      entry_latest['close'] <= entry_latest['ema20'] * 1.002)
        if not in_ema_zone:
            return False, 0, {}
        rules_passed.append('pullback_zone')
        
        # 4. RSI reclaim (stricter)
        rsi_reclaim = False
        if len(entry_df) >= 5:
            recent_rsi = entry_df['rsi'].iloc[-5:]
            if recent_rsi.min() < 42 and entry_latest['rsi'] > 52:
                rsi_reclaim = True
                score += 1
                rules_passed.append('rsi_reclaim')
        
        # 5. Close above EMA20
        closes_above = entry_latest['close'] > entry_latest['ema20']
        if not closes_above:
            return False, 0, {}
        rules_passed.append('close_above_ema20')
        
        # 6. Strong momentum
        min_rsi = self.config.get('min_rsi_momentum', 55)
        if entry_latest['rsi'] > min_rsi:
            score += 1
            rules_passed.append('strong_momentum')
        
        # 7. Regime RSI confirmation
        if regime_latest['rsi'] > 52:
            score += 1
            rules_passed.append('regime_rsi_strong')
        
        if score < self.normal_threshold:
            return False, 0, {}
        
        details = {
            'regime_ema20': regime_latest['ema20'],
            'regime_ema50': regime_latest['ema50'],
            'regime_rsi': regime_latest['rsi'],
            'entry_ema20': entry_latest['ema20'],
            'entry_ema50': entry_latest['ema50'],
            'entry_rsi': entry_latest['rsi'],
            'atr': entry_latest['atr'],
            'rules_passed': ','.join(rules_passed),
            'close': entry_latest['close']
        }
        
        return True, score, details
    
    def _check_short(self, regime_df, entry_df, regime_latest, entry_latest):
        """Check SHORT setup for V75."""
        score = 0
        rules_passed = []
        
        # 1. Regime: EMA20 < EMA50 on M5 (STRONGER)
        regime_aligned = (regime_latest['ema20'] < regime_latest['ema50'] and
                         regime_latest['close'] < regime_latest['ema20'])
        if not regime_aligned:
            return False, 0, {}
        score += 1
        rules_passed.append('regime_aligned')
        
        # 2. EMA20 slope negative on M5 (STRONGER)
        ema20_slope_m5 = Indicators.ema_slope(regime_df['ema20'], lookback=3)
        if ema20_slope_m5 < -regime_latest['atr'] * 0.05:
            score += 1
            rules_passed.append('ema20_slope_negative')
        
        # 3. Pullback to EMA20 zone on M1 (tighter)
        in_ema_zone = (entry_latest['close'] <= entry_latest['ema50'] and 
                      entry_latest['close'] >= entry_latest['ema20'] * 0.998)
        if not in_ema_zone:
            return False, 0, {}
        rules_passed.append('pullback_zone')
        
        # 4. RSI reclaim (stricter)
        rsi_reclaim = False
        if len(entry_df) >= 5:
            recent_rsi = entry_df['rsi'].iloc[-5:]
            if recent_rsi.max() > 58 and entry_latest['rsi'] < 48:
                rsi_reclaim = True
                score += 1
                rules_passed.append('rsi_reclaim')
        
        # 5. Close below EMA20
        closes_below = entry_latest['close'] < entry_latest['ema20']
        if not closes_below:
            return False, 0, {}
        rules_passed.append('close_below_ema20')
        
        # 6. Strong momentum
        min_rsi = self.config.get('min_rsi_momentum', 55)
        if entry_latest['rsi'] < (100 - min_rsi):
            score += 1
            rules_passed.append('strong_momentum')
        
        # 7. Regime RSI confirmation
        if regime_latest['rsi'] < 48:
            score += 1
            rules_passed.append('regime_rsi_weak')
        
        if score < self.normal_threshold:
            return False, 0, {}
        
        details = {
            'regime_ema20': regime_latest['ema20'],
            'regime_ema50': regime_latest['ema50'],
            'regime_rsi': regime_latest['rsi'],
            'entry_ema20': entry_latest['ema20'],
            'entry_ema50': entry_latest['ema50'],
            'entry_rsi': entry_latest['rsi'],
            'atr': entry_latest['atr'],
            'rules_passed': ','.join(rules_passed),
            'close': entry_latest['close']
        }
        
        return True, score, details
    
    def _classify_signal(self, score):
        """Classify signal strength."""
        if score >= self.strong_threshold:
            return 'STRONG'
        elif score >= self.normal_threshold:
            return 'NORMAL'
        return None
    
    def calculate_levels(self, direction, entry_price, atr):
        """Calculate SL and TP levels for V75."""
        sl_distance = self.config['sl_atr_multiplier'] * atr
        tp1_distance = self.config['tp1_atr_multiplier'] * atr
        tp2_distance = self.config['tp2_atr_multiplier'] * atr
        
        if direction == 'LONG':
            sl = entry_price - sl_distance
            tp1 = entry_price + tp1_distance
            tp2 = entry_price + tp2_distance
        else:
            sl = entry_price + sl_distance
            tp1 = entry_price - tp1_distance
            tp2 = entry_price - tp2_distance
        
        return sl, tp1, tp2
