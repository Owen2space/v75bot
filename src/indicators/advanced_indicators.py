import numpy as np
import pandas as pd

class AdvancedIndicators:
    """Advanced indicators for SMC/ICT strategy."""
    
    @staticmethod
    def adx(high, low, close, period=14):
        """Calculate Average Directional Index."""
        # Calculate +DM and -DM
        high_diff = high.diff()
        low_diff = -low.diff()
        
        plus_dm = high_diff.where((high_diff > low_diff) & (high_diff > 0), 0)
        minus_dm = low_diff.where((low_diff > high_diff) & (low_diff > 0), 0)
        
        # Calculate TR (True Range)
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # Smooth with Wilder's smoothing
        atr = tr.ewm(alpha=1/period, adjust=False).mean()
        plus_di = 100 * (plus_dm.ewm(alpha=1/period, adjust=False).mean() / atr)
        minus_di = 100 * (minus_dm.ewm(alpha=1/period, adjust=False).mean() / atr)
        
        # Calculate DX and ADX
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.ewm(alpha=1/period, adjust=False).mean()
        
        return adx
    
    @staticmethod
    def detect_swing_points(df, lookback=5):
        """Detect swing highs and swing lows."""
        df = df.copy()
        
        # Swing highs
        df['swing_high'] = False
        df['swing_low'] = False
        
        for i in range(lookback, len(df) - lookback):
            # Check if current high is highest in window
            window_highs = df['high'].iloc[i-lookback:i+lookback+1]
            if df['high'].iloc[i] == window_highs.max():
                df.loc[df.index[i], 'swing_high'] = True
            
            # Check if current low is lowest in window
            window_lows = df['low'].iloc[i-lookback:i+lookback+1]
            if df['low'].iloc[i] == window_lows.min():
                df.loc[df.index[i], 'swing_low'] = True
        
        return df
    
    @staticmethod
    def detect_market_structure(df):
        """Detect market structure (uptrend/downtrend/ranging)."""
        df = AdvancedIndicators.detect_swing_points(df)
        
        # Get recent swing points
        recent_highs = df[df['swing_high']]['high'].tail(3)
        recent_lows = df[df['swing_low']]['low'].tail(3)
        
        if len(recent_highs) < 2 or len(recent_lows) < 2:
            return 'RANGING', None
        
        # Check for higher highs and higher lows (uptrend)
        hh = recent_highs.iloc[-1] > recent_highs.iloc[-2]
        hl = recent_lows.iloc[-1] > recent_lows.iloc[-2]
        
        # Check for lower highs and lower lows (downtrend)
        lh = recent_highs.iloc[-1] < recent_highs.iloc[-2]
        ll = recent_lows.iloc[-1] < recent_lows.iloc[-2]
        
        if hh and hl:
            return 'UPTREND', recent_lows.iloc[-1]
        elif lh and ll:
            return 'DOWNTREND', recent_highs.iloc[-1]
        else:
            return 'RANGING', None
    
    @staticmethod
    def detect_order_blocks(df, structure):
        """Detect order blocks (last opposite candle before BOS)."""
        order_blocks = []
        
        if structure == 'UPTREND':
            # Find last bearish candle before recent bullish move
            for i in range(len(df) - 20, len(df)):
                if df['close'].iloc[i] < df['open'].iloc[i]:  # Bearish candle
                    # Check if followed by bullish move
                    if i < len(df) - 5:
                        future_high = df['high'].iloc[i+1:i+6].max()
                        if future_high > df['high'].iloc[i] * 1.002:
                            order_blocks.append({
                                'type': 'BULLISH_OB',
                                'high': df['high'].iloc[i],
                                'low': df['low'].iloc[i],
                                'index': i
                            })
        
        elif structure == 'DOWNTREND':
            # Find last bullish candle before recent bearish move
            for i in range(len(df) - 20, len(df)):
                if df['close'].iloc[i] > df['open'].iloc[i]:  # Bullish candle
                    # Check if followed by bearish move
                    if i < len(df) - 5:
                        future_low = df['low'].iloc[i+1:i+6].min()
                        if future_low < df['low'].iloc[i] * 0.998:
                            order_blocks.append({
                                'type': 'BEARISH_OB',
                                'high': df['high'].iloc[i],
                                'low': df['low'].iloc[i],
                                'index': i
                            })
        
        return order_blocks[-3:] if order_blocks else []  # Return last 3
    
    @staticmethod
    def detect_fair_value_gaps(df):
        """Detect fair value gaps (imbalances)."""
        fvgs = []
        
        for i in range(2, len(df)):
            # Bullish FVG: Gap between candle[i-2] high and candle[i] low
            if df['low'].iloc[i] > df['high'].iloc[i-2]:
                fvgs.append({
                    'type': 'BULLISH_FVG',
                    'top': df['low'].iloc[i],
                    'bottom': df['high'].iloc[i-2],
                    'index': i
                })
            
            # Bearish FVG: Gap between candle[i-2] low and candle[i] high
            elif df['high'].iloc[i] < df['low'].iloc[i-2]:
                fvgs.append({
                    'type': 'BEARISH_FVG',
                    'top': df['low'].iloc[i-2],
                    'bottom': df['high'].iloc[i],
                    'index': i
                })
        
        return fvgs[-5:] if fvgs else []  # Return last 5
    
    @staticmethod
    def is_in_killzone(current_time, timezone='Europe/London'):
        """Check if current time is in a killzone."""
        import pytz
        from datetime import datetime
        
        tz = pytz.timezone(timezone)
        if isinstance(current_time, str):
            current_time = datetime.fromisoformat(current_time)
        
        if not current_time.tzinfo:
            current_time = tz.localize(current_time)
        else:
            current_time = current_time.astimezone(tz)
        
        hour = current_time.hour
        
        # London killzone: 08:00-10:00
        if 8 <= hour < 10:
            return True, 'LONDON'
        
        # NY killzone: 13:00-15:00
        if 13 <= hour < 15:
            return True, 'NY'
        
        return False, None
    
    @staticmethod
    def detect_liquidity_grab(df, lookback=10):
        """Detect liquidity grabs (stop hunts)."""
        if len(df) < lookback + 5:
            return False, None
        
        recent = df.tail(lookback)
        latest = df.iloc[-1]
        
        # Bullish liquidity grab: Price sweeps recent low then reverses
        recent_low = recent['low'].min()
        if latest['low'] <= recent_low * 0.9995:  # Swept low
            # Check for reversal
            if latest['close'] > latest['open']:  # Bullish candle
                return True, 'BULLISH_GRAB'
        
        # Bearish liquidity grab: Price sweeps recent high then reverses
        recent_high = recent['high'].max()
        if latest['high'] >= recent_high * 1.0005:  # Swept high
            # Check for reversal
            if latest['close'] < latest['open']:  # Bearish candle
                return True, 'BEARISH_GRAB'
        
        return False, None
    
    @staticmethod
    def is_bullish_engulfing(df):
        """Check for bullish engulfing pattern."""
        if len(df) < 2:
            return False
        
        prev = df.iloc[-2]
        curr = df.iloc[-1]
        
        # Previous candle bearish
        prev_bearish = prev['close'] < prev['open']
        # Current candle bullish
        curr_bullish = curr['close'] > curr['open']
        # Current engulfs previous
        engulfs = curr['open'] <= prev['close'] and curr['close'] >= prev['open']
        
        return prev_bearish and curr_bullish and engulfs
    
    @staticmethod
    def is_bearish_engulfing(df):
        """Check for bearish engulfing pattern."""
        if len(df) < 2:
            return False
        
        prev = df.iloc[-2]
        curr = df.iloc[-1]
        
        # Previous candle bullish
        prev_bullish = prev['close'] > prev['open']
        # Current candle bearish
        curr_bearish = curr['close'] < curr['open']
        # Current engulfs previous
        engulfs = curr['open'] >= prev['close'] and curr['close'] <= prev['open']
        
        return prev_bullish and curr_bearish and engulfs
    
    @staticmethod
    def is_pin_bar(df, ratio=0.6):
        """Check for pin bar (hammer/shooting star)."""
        if len(df) < 1:
            return False, None
        
        candle = df.iloc[-1]
        body = abs(candle['close'] - candle['open'])
        total_range = candle['high'] - candle['low']
        
        if total_range == 0:
            return False, None
        
        upper_wick = candle['high'] - max(candle['open'], candle['close'])
        lower_wick = min(candle['open'], candle['close']) - candle['low']
        
        # Bullish pin bar (hammer): Long lower wick
        if lower_wick > total_range * ratio and body < total_range * 0.3:
            return True, 'BULLISH_PIN'
        
        # Bearish pin bar (shooting star): Long upper wick
        if upper_wick > total_range * ratio and body < total_range * 0.3:
            return True, 'BEARISH_PIN'
        
        return False, None
