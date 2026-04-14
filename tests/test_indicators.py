import pytest
import pandas as pd
import numpy as np
from src.indicators.indicators import Indicators

@pytest.fixture
def sample_prices():
    """Generate sample price data."""
    np.random.seed(42)
    n = 100
    base = 100.0
    
    prices = [base]
    for _ in range(n - 1):
        change = np.random.randn() * 0.5
        prices.append(prices[-1] + change)
    
    return pd.Series(prices)

@pytest.fixture
def sample_ohlc():
    """Generate sample OHLC data."""
    np.random.seed(42)
    n = 100
    
    df = pd.DataFrame({
        'open': 100 + np.random.randn(n),
        'high': 101 + np.random.randn(n),
        'low': 99 + np.random.randn(n),
        'close': 100 + np.random.randn(n),
        'volume': np.random.randint(1000, 10000, n)
    })
    
    return df

def test_ema_calculation(sample_prices):
    """Test EMA calculation."""
    ema = Indicators.ema(sample_prices, 20)
    
    assert len(ema) == len(sample_prices)
    assert not ema.iloc[-1] != ema.iloc[-1]  # Not NaN
    
    # EMA should be smoother than raw prices
    assert ema.std() < sample_prices.std()

def test_rsi_calculation(sample_prices):
    """Test RSI calculation."""
    rsi = Indicators.rsi(sample_prices, 14)
    
    assert len(rsi) == len(sample_prices)
    
    # RSI should be between 0 and 100
    valid_rsi = rsi.dropna()
    assert (valid_rsi >= 0).all()
    assert (valid_rsi <= 100).all()

def test_atr_calculation(sample_ohlc):
    """Test ATR calculation."""
    atr = Indicators.atr(
        sample_ohlc['high'],
        sample_ohlc['low'],
        sample_ohlc['close'],
        14
    )
    
    assert len(atr) == len(sample_ohlc)
    
    # ATR should be positive
    valid_atr = atr.dropna()
    assert (valid_atr > 0).all()

def test_vwap_calculation(sample_ohlc):
    """Test VWAP calculation."""
    vwap = Indicators.vwap(
        sample_ohlc['high'],
        sample_ohlc['low'],
        sample_ohlc['close'],
        sample_ohlc['volume']
    )
    
    assert len(vwap) == len(sample_ohlc)
    assert not vwap.iloc[-1] != vwap.iloc[-1]  # Not NaN

def test_calculate_all(sample_ohlc):
    """Test calculating all indicators at once."""
    df = Indicators.calculate_all(sample_ohlc, has_volume=True)
    
    # Check all indicators present
    assert 'ema20' in df.columns
    assert 'ema50' in df.columns
    assert 'rsi' in df.columns
    assert 'atr' in df.columns
    assert 'vwap' in df.columns
    
    # Check data integrity
    assert len(df) == len(sample_ohlc)

def test_calculate_all_no_volume(sample_ohlc):
    """Test calculating indicators without volume."""
    df = sample_ohlc.drop('volume', axis=1)
    result = Indicators.calculate_all(df, has_volume=False)
    
    assert 'ema20' in result.columns
    assert 'rsi' in result.columns
    assert 'vwap' in result.columns
    
    # VWAP should be NaN without volume
    assert result['vwap'].isna().all()

def test_ema_slope_positive():
    """Test EMA slope with uptrend."""
    series = pd.Series([100, 101, 102, 103, 104])
    slope = Indicators.ema_slope(series, lookback=3)
    assert slope > 0

def test_ema_slope_negative():
    """Test EMA slope with downtrend."""
    series = pd.Series([104, 103, 102, 101, 100])
    slope = Indicators.ema_slope(series, lookback=3)
    assert slope < 0

def test_ema_slope_flat():
    """Test EMA slope with flat trend."""
    series = pd.Series([100, 100, 100, 100, 100])
    slope = Indicators.ema_slope(series, lookback=3)
    assert abs(slope) < 0.01

def test_ema_slope_insufficient_data():
    """Test EMA slope with insufficient data."""
    series = pd.Series([100, 101])
    slope = Indicators.ema_slope(series, lookback=3)
    assert slope == 0
