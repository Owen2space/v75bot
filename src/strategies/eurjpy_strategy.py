import pandas as pd
import numpy as np
from src.indicators.indicators import Indicators

class EURJPYStrategy:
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
        min_adx = self.config.get('min_adx', 28)
        if trend_latest['adx'] < min_adx:
            return False
        return True
    
    def _check_long(self, trend_df, entry_df, trend_latest, entry_latest):
        score = 0
        rules_passed = []
        ema_gap = (trend_latest['ema20'] - trend_latest['ema50']) / trend_latest['atr']
        if not (trend_latest['ema20'] > trend_latest['ema50'] and ema_gap > 0.5 and trend_latest['rsi'] > 55 and trend_latest['close'] > trend_latest['ema20'] and trend_latest['adx'] > 28):
            return False, 0, {}
        score += 2
        rules_passed.append('very_strong_trend')
        if not pd.isna(trend_latest['vwap']) and trend_latest['close'] > trend_latest['vwap']:
            score += 1
            rules_passed.append('vwap')
        if not (entry_latest['close'] >= entry_latest['ema50'] and entry_latest['close'] <= entry_latest['ema20'] * 1.005):
            return False, 0, {}
        score += 1
        rules_passed.append('pullback')
        if entry_latest['close'] <= entry_latest['ema20']:
            return False, 0, {}
        score += 1
        rules_passed.append('close_above')
        if entry_latest['rsi'] > self.config.get('min_rsi_momentum', 65):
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
        details = {'trend_ema20': trend_latest['ema20'], 'trend_ema50': trend_latest['ema50'], 'trend_rsi': trend_latest['rsi'], 'trend_adx': trend_latest['adx'], 'entry_rsi': entry_latest['rsi'], 'vwap': trend_latest.get('vwap', np.nan), 'atr': entry_latest['atr'], 'spread': entry_latest.get('spread', 0), 'rules_passed': ','.join(rules_passed), 'close': entry_latest['close']}
        return True, score, details
    
    def _check_short(self, trend_df, entry_df, trend_latest, entry_latest):
        score = 0
        rules_passed = []
        ema_gap = (trend_latest['ema50'] - trend_latest['ema20']) / trend_latest['atr']
        if not (trend_latest['ema20'] < trend_latest['ema50'] and ema_gap > 0.5 and trend_latest['rsi'] < 45 and trend_latest['close'] < trend_latest['ema20'] and trend_latest['adx'] > 28):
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
        details = {'trend_ema20': trend_latest['ema20'], 'trend_ema50': trend_latest['ema50'], 'trend_rsi': trend_latest['rsi'], 'trend_adx': trend_latest['adx'], 'entry_rsi': entry_latest['rsi'], 'vwap': trend_latest.get('vwap', np.nan), 'atr': entry_latest['atr'], 'spread': entry_latest.get('spread', 0), 'rules_passed': ','.join(rules_passed), 'close': entry_latest['close']}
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
