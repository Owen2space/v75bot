import pytest
import pandas as pd
import numpy as np
from src.strategies.forex_strategy import ForexStrategy
from src.strategies.v75_strategy import V75Strategy
from src.indicators.indicators import Indicators

@pytest.fixture
def forex_config():
    return {
        'lot_size': 0.01,
        'trend_timeframe': 'M15',
        'entry_timeframe': 'M5',
        'max_spread': 0.5,
        'atr_min_multiplier': 0.5,
        'atr_max_multiplier': 3.0,
        'sl_atr_multiplier': 1.2,
        'tp1_atr_multiplier': 1.0,
        'tp2_atr_multiplier': 1.8,
        'be_atr_multiplier': 0.8,
        'trail_atr_multiplier': 0.8,
        'time_exit_candles': 20,
        'sessions': []
    }

@pytest.fixture
def confidence_config():
    return {
        'strong_confirm_score_threshold': 4,
        'normal_confirm_score_threshold': 3
    }

@pytest.fixture
def sample_data():
    """Generate sample candle data."""
    np.random.seed(42)
    n = 100
    
    df = pd.DataFrame({
        'time': pd.date_range(start='2024-01-01', periods=n, freq='5min'),
        'open': 1.1000 + np.random.randn(n) * 0.001,
        'high': 1.1005 + np.random.randn(n) * 0.001,
        'low': 1.0995 + np.random.randn(n) * 0.001,
        'close': 1.1000 + np.random.randn(n) * 0.001,
        'volume': np.random.randint(100, 1000, n),
        'spread': 0.0002
    })
    
    return df

def test_forex_strategy_initialization(forex_config, confidence_config):
    """Test Forex strategy initialization."""
    strategy = ForexStrategy(forex_config, confidence_config, None)
    assert strategy.config == forex_config
    assert strategy.strong_threshold == 4
    assert strategy.normal_threshold == 3

def test_forex_strategy_filters(forex_config, confidence_config, sample_data):
    """Test Forex strategy filters."""
    strategy = ForexStrategy(forex_config, confidence_config, None)
    
    # Calculate indicators
    df = Indicators.calculate_all(sample_data, has_volume=True)
    latest = df.iloc[-1]
    
    # Should pass with normal spread and ATR
    result = strategy._check_filters(latest, 'EURUSD')
    assert isinstance(result, bool)

def test_forex_calculate_levels(forex_config, confidence_config):
    """Test level calculation."""
    strategy = ForexStrategy(forex_config, confidence_config, None)
    
    entry_price = 1.1000
    atr = 0.0010
    
    # LONG
    sl, tp1, tp2 = strategy.calculate_levels('LONG', entry_price, atr)
    assert sl < entry_price
    assert tp1 > entry_price
    assert tp2 > tp1
    
    # SHORT
    sl, tp1, tp2 = strategy.calculate_levels('SHORT', entry_price, atr)
    assert sl > entry_price
    assert tp1 < entry_price
    assert tp2 < tp1

def test_v75_strategy_initialization(confidence_config):
    """Test V75 strategy initialization."""
    v75_config = {
        'lot_size': 0.001,
        'regime_timeframe': 'M5',
        'entry_timeframe': 'M1',
        'spike_k': 2.5,
        'chop_rsi_lower': 45,
        'chop_rsi_upper': 55,
        'chop_candles': 10,
        'atr_min_multiplier': 0.5,
        'atr_max_multiplier': 3.0,
        'sl_atr_multiplier': 1.4,
        'tp1_atr_multiplier': 0.9,
        'tp2_atr_multiplier': 1.5,
        'be_atr_multiplier': 0.6,
        'trail_atr_multiplier': 0.6,
        'time_exit_candles': 15
    }
    
    strategy = V75Strategy(v75_config, confidence_config, None)
    assert strategy.config == v75_config
    assert strategy.strong_threshold == 4

def test_indicators_calculation(sample_data):
    """Test indicator calculations."""
    df = Indicators.calculate_all(sample_data, has_volume=True)
    
    # Check all indicators are calculated
    assert 'ema20' in df.columns
    assert 'ema50' in df.columns
    assert 'rsi' in df.columns
    assert 'atr' in df.columns
    assert 'vwap' in df.columns
    
    # Check no NaN in recent data
    assert not df['ema20'].iloc[-1] != df['ema20'].iloc[-1]  # NaN check
    assert not df['rsi'].iloc[-1] != df['rsi'].iloc[-1]

def test_ema_slope():
    """Test EMA slope calculation."""
    series = pd.Series([1.0, 1.1, 1.2, 1.3, 1.4])
    slope = Indicators.ema_slope(series, lookback=3)
    assert slope > 0  # Upward slope
    
    series = pd.Series([1.4, 1.3, 1.2, 1.1, 1.0])
    slope = Indicators.ema_slope(series, lookback=3)
    assert slope < 0  # Downward slope
