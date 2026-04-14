import pandas as pd
import numpy as np
from src.indicators.indicators import Indicators
from src.indicators.advanced_indicators import AdvancedIndicators

class SMCStrategy:
    """
    Smart Money Concepts + ICT Strategy
    
    Based on institutional order flow, market structure, and liquidity.
    Much more robust than simple EMA crossovers.
    """
    
    def __init__(self, symbol_config, confidence_config, logger):
        self.config = symbol_config
        self.confidence_config = confidence_config
        self.logger = logger
        
        self.strong_threshold = confidence_config['strong_confirm_score_threshold']
        self.normal_threshold = confidence_config['normal_confirm_score_threshold']
    
    def analyze(self, h4_df, h1_df, entry_df, symbol):
        """
        Analyze using multiple timeframes for market structure.
        
        Args:
            h4_df: H4 timeframe for major trend
            h1_df: H1 timeframe for structure
            entry_df: M5/M15 for entry timing
            symbol: Symbol name
        
        Returns:
            (signal_type, direction, confidence_score, details)
        """
        if len(h4_df) < 200 or len(h1_df) < 100 or len(entry_df) < 50:
            return None, None, 0, {}
        
        # Calculate all indicators
        h4_df = Indicators.calculate_all(h4_df, has_volume=True)
        h1_df = Indicators.calculate_all(h1_df, has_volume=True)
        entry_df = Indicators.calculate_all(entry_df, has_volume=True)
        
        # Add ADX
        h4_df['adx'] = AdvancedIndicators.adx(h4_df['high'], h4_df['low'], h4_df['close'])
        h1_df['adx'] = AdvancedIndicators.adx(h1_df['high'], h1_df['low'], h1_df['close'])
        
        # Get latest values
        h4_latest = h4_df.iloc[-1]
        h1_latest = h1_df.iloc[-1]
        entry_latest = entry_df.iloc[-1]
        
        # Check killzone - VERY RELAXED (allow all sessions)
        in_killzone, killzone_name = AdvancedIndicators.is_in_killzone(entry_latest['time'])
        if not in_killzone:
            # Allow extended hours including Asian session
            hour = entry_latest['time'].hour if hasattr(entry_latest['time'], 'hour') else 10
            if 0 <= hour < 4:
                in_killzone, killzone_name = True, 'ASIAN'
            elif 7 <= hour < 11:
                in_killzone, killzone_name = True, 'LONDON_EXTENDED'
            elif 12 <= hour < 16:
                in_killzone, killzone_name = True, 'NY_EXTENDED'
            else:
                in_killzone, killzone_name = True, 'OTHER'  # Allow all hours
        
        # Check trend filter (H4)
        if not self._check_trend_filter(h4_df, h4_latest):
            return None, None, 0, {}
        
        # Detect market structure (H1)
        structure, key_level = AdvancedIndicators.detect_market_structure(h1_df)
        
        if structure == 'RANGING':
            return None, None, 0, {}  # Don't trade ranging markets
        
        # Check LONG setup
        if structure == 'UPTREND':
            signal, score, details = self._check_long_setup(
                h4_df, h1_df, entry_df, h4_latest, h1_latest, entry_latest, key_level, killzone_name
            )
            if signal:
                return self._classify_signal(score), 'LONG', score, details
        
        # Check SHORT setup
        elif structure == 'DOWNTREND':
            signal, score, details = self._check_short_setup(
                h4_df, h1_df, entry_df, h4_latest, h1_latest, entry_latest, key_level, killzone_name
            )
            if signal:
                return self._classify_signal(score), 'SHORT', score, details
        
        return None, None, 0, {}
    
    def _check_trend_filter(self, h4_df, h4_latest):
        """Check H4 trend filter - VERY RELAXED."""
        # No ADX filter - allow all market conditions
        return True
    
    def _check_long_setup(self, h4_df, h1_df, entry_df, h4_latest, h1_latest, entry_latest, key_level, killzone):
        """Check LONG setup using SMC concepts."""
        score = 0
        rules_passed = []
        
        # 1. Market Structure - UPTREND (already confirmed)
        score += 1
        rules_passed.append('uptrend_structure')
        
        # 2. ADX shows trending market (OPTIONAL - don't require)
        if h1_latest.get('adx', 0) > 20:  # Lowered from 25
            score += 1
            rules_passed.append('adx_trending')
        
        # 3. Price above key EMAs
        if entry_latest['close'] > entry_latest['ema50']:
            score += 1
            rules_passed.append('above_ema50')
        
        # 4. Detect order blocks (OPTIONAL)
        order_blocks = AdvancedIndicators.detect_order_blocks(h1_df, 'UPTREND')
        in_order_block = False
        if order_blocks:
            for ob in order_blocks:
                if ob['low'] * 0.995 <= entry_latest['close'] <= ob['high'] * 1.005:  # Wider zone
                    in_order_block = True
                    score += 1
                    rules_passed.append('near_order_block')
                    break
        
        # 5. Fair value gap (OPTIONAL)
        fvgs = AdvancedIndicators.detect_fair_value_gaps(entry_df)
        in_fvg = False
        if fvgs:
            for fvg in fvgs:
                if fvg['type'] == 'BULLISH_FVG':
                    if fvg['bottom'] * 0.995 <= entry_latest['close'] <= fvg['top'] * 1.005:
                        in_fvg = True
                        score += 1
                        rules_passed.append('near_fvg')
                        break
        
        # 6. Liquidity grab (BONUS)
        grabbed, grab_type = AdvancedIndicators.detect_liquidity_grab(entry_df)
        if grabbed and grab_type == 'BULLISH_GRAB':
            score += 1
            rules_passed.append('liquidity_grab')
        
        # 7. Candlestick confirmation (BONUS)
        if AdvancedIndicators.is_bullish_engulfing(entry_df):
            score += 1
            rules_passed.append('bullish_engulfing')
        
        is_pin, pin_type = AdvancedIndicators.is_pin_bar(entry_df)
        if is_pin and pin_type == 'BULLISH_PIN':
            score += 1
            rules_passed.append('bullish_pin')
        
        # 8. RSI confirmation
        if 45 < entry_latest['rsi'] < 70:  # Relaxed from 50-70
            score += 1
            rules_passed.append('rsi_bullish')
        
        # 9. Killzone (REQUIRED - but we're in it already)
        score += 1
        rules_passed.append(f'killzone_{killzone}')
        
        # Must have minimum score
        if score < self.normal_threshold:
            return False, 0, {}
        
        details = {
            'h4_adx': h4_latest.get('adx', 0),
            'h1_adx': h1_latest.get('adx', 0),
            'entry_rsi': entry_latest['rsi'],
            'entry_ema20': entry_latest['ema20'],
            'entry_ema50': entry_latest['ema50'],
            'atr': entry_latest['atr'],
            'spread': entry_latest.get('spread', 0),
            'rules_passed': ','.join(rules_passed),
            'close': entry_latest['close'],
            'killzone': killzone,
            'in_order_block': in_order_block,
            'in_fvg': in_fvg
        }
        
        return True, score, details
    
    def _check_short_setup(self, h4_df, h1_df, entry_df, h4_latest, h1_latest, entry_latest, key_level, killzone):
        """Check SHORT setup using SMC concepts - RELAXED."""
        score = 0
        rules_passed = []
        
        # 1. Market Structure - DOWNTREND (already confirmed)
        score += 1
        rules_passed.append('downtrend_structure')
        
        # 2. ADX shows trending market (OPTIONAL - don't require)
        if h1_latest.get('adx', 0) > 20:  # Lowered from 25
            score += 1
            rules_passed.append('adx_trending')
        
        # 3. Price below key EMAs
        if entry_latest['close'] < entry_latest['ema50']:
            score += 1
            rules_passed.append('below_ema50')
        
        # 4. Detect order blocks (OPTIONAL)
        order_blocks = AdvancedIndicators.detect_order_blocks(h1_df, 'DOWNTREND')
        in_order_block = False
        if order_blocks:
            for ob in order_blocks:
                if ob['low'] * 0.995 <= entry_latest['close'] <= ob['high'] * 1.005:  # Wider zone
                    in_order_block = True
                    score += 1
                    rules_passed.append('near_order_block')
                    break
        
        # 5. Fair value gap (OPTIONAL)
        fvgs = AdvancedIndicators.detect_fair_value_gaps(entry_df)
        in_fvg = False
        if fvgs:
            for fvg in fvgs:
                if fvg['type'] == 'BEARISH_FVG':
                    if fvg['bottom'] * 0.995 <= entry_latest['close'] <= fvg['top'] * 1.005:
                        in_fvg = True
                        score += 1
                        rules_passed.append('near_fvg')
                        break
        
        # 6. Liquidity grab (BONUS)
        grabbed, grab_type = AdvancedIndicators.detect_liquidity_grab(entry_df)
        if grabbed and grab_type == 'BEARISH_GRAB':
            score += 1
            rules_passed.append('liquidity_grab')
        
        # 7. Candlestick confirmation (BONUS)
        if AdvancedIndicators.is_bearish_engulfing(entry_df):
            score += 1
            rules_passed.append('bearish_engulfing')
        
        is_pin, pin_type = AdvancedIndicators.is_pin_bar(entry_df)
        if is_pin and pin_type == 'BEARISH_PIN':
            score += 1
            rules_passed.append('bearish_pin')
        
        # 8. RSI confirmation
        if 30 < entry_latest['rsi'] < 55:  # Relaxed from 30-50
            score += 1
            rules_passed.append('rsi_bearish')
        
        # 9. Killzone (REQUIRED - but we're in it already)
        score += 1
        rules_passed.append(f'killzone_{killzone}')
        
        # Must have minimum score
        if score < self.normal_threshold:
            return False, 0, {}
        
        details = {
            'h4_adx': h4_latest.get('adx', 0),
            'h1_adx': h1_latest.get('adx', 0),
            'entry_rsi': entry_latest['rsi'],
            'entry_ema20': entry_latest['ema20'],
            'entry_ema50': entry_latest['ema50'],
            'atr': entry_latest['atr'],
            'spread': entry_latest.get('spread', 0),
            'rules_passed': ','.join(rules_passed),
            'close': entry_latest['close'],
            'killzone': killzone,
            'in_order_block': in_order_block,
            'in_fvg': in_fvg
        }
        
        return True, score, details
    
    def _classify_signal(self, score):
        """Classify signal strength."""
        if score >= self.strong_threshold:
            return 'STRONG'
        elif score >= self.normal_threshold:
            return 'NORMAL'
        return None
    
    def calculate_levels(self, direction, entry_price, atr, details=None):
        """Calculate SL and TP levels with better risk-reward."""
        # Tighter stop loss
        sl_distance = self.config.get('sl_atr_multiplier', 1.0) * atr
        
        # Better risk-reward ratios
        tp1_distance = self.config.get('tp1_atr_multiplier', 2.0) * atr  # 2:1 RR
        tp2_distance = self.config.get('tp2_atr_multiplier', 3.0) * atr  # 3:1 RR
        
        if direction == 'LONG':
            sl = entry_price - sl_distance
            tp1 = entry_price + tp1_distance
            tp2 = entry_price + tp2_distance
        else:
            sl = entry_price + sl_distance
            tp1 = entry_price - tp1_distance
            tp2 = entry_price - tp2_distance
        
        return sl, tp1, tp2
