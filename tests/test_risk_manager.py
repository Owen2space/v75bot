import pytest
from src.risk.risk_manager import RiskManager
from src.utils.timezone_helper import TimezoneHelper
from src.utils.logger import TradingLogger

@pytest.fixture
def risk_manager():
    config = {
        'global_limits': {
            'max_trades_per_day': 4,
            'max_consecutive_losses': 2,
            'daily_max_loss_usd': 100.0,
            'daily_max_loss_r': 5.0,
            'max_open_positions': 2,
            'cooldown_after_close_seconds': 300
        },
        'risk': {
            'max_risk_usd_per_trade': 30.0
        }
    }
    tz_helper = TimezoneHelper('Europe/London')
    logger = TradingLogger()
    return RiskManager(config, tz_helper, logger)

def test_initial_state(risk_manager):
    """Test initial risk manager state."""
    assert risk_manager.trades_today == 0
    assert risk_manager.consecutive_losses == 0
    assert risk_manager.daily_pnl_usd == 0.0
    assert risk_manager.open_positions_count == 0

def test_can_open_trade_initial(risk_manager):
    """Test can open trade initially."""
    can_trade, reason = risk_manager.can_open_trade(20.0)
    assert can_trade is True
    assert reason == "OK"

def test_max_trades_per_day(risk_manager):
    """Test max trades per day limit."""
    # Open 4 trades
    for i in range(4):
        risk_manager.record_trade_open(1)
    
    # 5th trade should be blocked
    can_trade, reason = risk_manager.can_open_trade(20.0)
    assert can_trade is False
    assert "Max trades per day" in reason

def test_max_consecutive_losses(risk_manager):
    """Test max consecutive losses limit."""
    # Record 2 consecutive losses
    risk_manager.record_trade_open(1)
    risk_manager.record_trade_close(1, -10.0, -1.0)
    
    risk_manager.record_trade_open(1)
    risk_manager.record_trade_close(1, -10.0, -1.0)
    
    # Next trade should be blocked
    can_trade, reason = risk_manager.can_open_trade(20.0)
    assert can_trade is False
    assert "consecutive losses" in reason

def test_consecutive_losses_reset_on_win(risk_manager):
    """Test consecutive losses reset on winning trade."""
    # Loss
    risk_manager.record_trade_open(1)
    risk_manager.record_trade_close(1, -10.0, -1.0)
    assert risk_manager.consecutive_losses == 1
    
    # Win
    risk_manager.record_trade_open(1)
    risk_manager.record_trade_close(1, 20.0, 2.0)
    assert risk_manager.consecutive_losses == 0

def test_daily_max_loss_usd(risk_manager):
    """Test daily max loss USD limit."""
    # Temporarily increase consecutive loss limit to test USD limit
    risk_manager.max_consecutive_losses = 10
    
    # Record losses totaling more than limit
    risk_manager.record_trade_open(1)
    risk_manager.record_trade_close(1, -60.0, -2.0)
    
    risk_manager.record_trade_open(1)
    risk_manager.record_trade_close(1, -50.0, -1.5)
    
    # Next trade should be blocked
    can_trade, reason = risk_manager.can_open_trade(20.0)
    assert can_trade is False
    assert "daily_max_loss_usd" in reason.lower() or "daily max loss" in reason.lower()

def test_max_open_positions(risk_manager):
    """Test max open positions limit."""
    # Open 2 positions
    risk_manager.record_trade_open(2)
    
    # Can't open more
    can_trade, reason = risk_manager.can_open_trade(20.0)
    assert can_trade is False
    assert "Max open positions" in reason

def test_per_trade_risk_limit(risk_manager):
    """Test per-trade risk limit."""
    # Try to open trade with excessive risk
    can_trade, reason = risk_manager.can_open_trade(50.0)
    assert can_trade is False
    assert "exceeds max" in reason

def test_can_open_positions(risk_manager):
    """Test can open N positions."""
    # Can open 2 positions with valid risk
    can_trade, reason = risk_manager.can_open_positions(2, 10.0)
    assert can_trade is True
    
    # Can't open 3 positions (exceeds max)
    can_trade, reason = risk_manager.can_open_positions(3, 10.0)
    assert can_trade is False

def test_position_tracking(risk_manager):
    """Test position count tracking."""
    assert risk_manager.open_positions_count == 0
    
    risk_manager.record_trade_open(2)
    assert risk_manager.open_positions_count == 2
    
    risk_manager.record_trade_close(1, 10.0, 1.0)
    assert risk_manager.open_positions_count == 1
    
    risk_manager.record_trade_close(1, 10.0, 1.0)
    assert risk_manager.open_positions_count == 0
