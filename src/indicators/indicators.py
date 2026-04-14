import numpy as np
import pandas as pd

class Indicators:
    """Technical indicators for strategy."""
    
    @staticmethod
    def ema(data, period):
        """Calculate Exponential Moving Average."""
        return data.ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def rsi(data, period=14):
        """Calculate Relative Strength Index."""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    @staticmethod
    def atr(high, low, close, period=14):
        """Calculate Average True Range."""
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        return tr.rolling(window=period).mean()
    
    @staticmethod
    def vwap(high, low, close, volume):
        """Calculate Volume Weighted Average Price (intraday)."""
        typical_price = (high + low + close) / 3
        return (typical_price * volume).cumsum() / volume.cumsum()
    
    @staticmethod
    def adx(high, low, close, period=14):
        """Calculate Average Directional Index."""
        # Calculate +DM and -DM
        high_diff = high.diff()
        low_diff = -low.diff()
        
        plus_dm = high_diff.where((high_diff > low_diff) & (high_diff > 0), 0)
        minus_dm = low_diff.where((low_diff > high_diff) & (low_diff > 0), 0)
        
        # Calculate ATR
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        
        # Calculate +DI and -DI
        plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)
        
        # Calculate DX and ADX
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(window=period).mean()
        
        return adx
    
    @staticmethod
    def calculate_all(df, has_volume=True):
        """Calculate all indicators for a dataframe."""
        df = df.copy()
        
        # EMAs
        df['ema20'] = Indicators.ema(df['close'], 20)
        df['ema50'] = Indicators.ema(df['close'], 50)
        
        # RSI
        df['rsi'] = Indicators.rsi(df['close'], 14)
        
        # ATR
        df['atr'] = Indicators.atr(df['high'], df['low'], df['close'], 14)
        
        # ADX
        df['adx'] = Indicators.adx(df['high'], df['low'], df['close'], 14)
        
        # VWAP (if volume available)
        if has_volume and 'volume' in df.columns:
            df['vwap'] = Indicators.vwap(df['high'], df['low'], df['close'], df['volume'])
        else:
            df['vwap'] = np.nan
        
        return df
    
    @staticmethod
    def ema_slope(ema_series, lookback=3):
        """Calculate EMA slope (positive/negative/flat)."""
        if len(ema_series) < lookback + 1:
            return 0
        recent = ema_series.iloc[-lookback:]
        slope = (recent.iloc[-1] - recent.iloc[0]) / lookback
        return slope
