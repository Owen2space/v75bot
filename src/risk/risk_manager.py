from datetime import datetime

class RiskManager:
    """Global risk management across all symbols."""
    
    def __init__(self, config, timezone_helper, logger):
        self.config = config
        self.tz_helper = timezone_helper
        self.logger = logger
        
        # Global limits
        self.max_trades_per_day = config['global_limits']['max_trades_per_day']
        self.max_consecutive_losses = config['global_limits']['max_consecutive_losses']
        self.daily_max_loss_usd = config['global_limits']['daily_max_loss_usd']
        self.daily_max_loss_r = config['global_limits']['daily_max_loss_r']
        self.max_open_positions = config['global_limits']['max_open_positions']
        self.cooldown_seconds = config['global_limits']['cooldown_after_close_seconds']
        self.max_risk_usd_per_trade = config['risk']['max_risk_usd_per_trade']
        
        # State tracking
        self.reset_daily_state()
        self.last_close_time = None
    
    def reset_daily_state(self):
        """Reset daily counters."""
        self.trades_today = 0
        self.consecutive_losses = 0
        self.daily_pnl_usd = 0.0
        self.daily_pnl_r = 0.0
        self.open_positions_count = 0
        self.last_reset_time = self.tz_helper.now()
        self.logger.info("Daily state reset")
    
    def check_daily_reset(self):
        """Check if we need to reset for a new day."""
        if self.tz_helper.is_new_day(self.last_reset_time):
            self.reset_daily_state()
    
    def can_open_trade(self, estimated_risk_usd):
        """Check if we can open a new trade."""
        self.check_daily_reset()
        
        # Check trade count
        if self.trades_today >= self.max_trades_per_day:
            self.logger.log_risk_limit('max_trades_per_day', f'{self.trades_today}/{self.max_trades_per_day}')
            return False, "Max trades per day reached"
        
        # Check consecutive losses
        if self.consecutive_losses >= self.max_consecutive_losses:
            self.logger.log_risk_limit('max_consecutive_losses', f'{self.consecutive_losses}/{self.max_consecutive_losses}')
            return False, "Max consecutive losses reached"
        
        # Check daily loss limit
        if self.daily_pnl_usd <= -self.daily_max_loss_usd:
            self.logger.log_risk_limit('daily_max_loss_usd', f'{self.daily_pnl_usd:.2f}/{-self.daily_max_loss_usd:.2f}')
            return False, "Daily max loss (USD) reached"
        
        if self.daily_pnl_r <= -self.daily_max_loss_r:
            self.logger.log_risk_limit('daily_max_loss_r', f'{self.daily_pnl_r:.2f}/{-self.daily_max_loss_r:.2f}')
            return False, "Daily max loss (R) reached"
        
        # Check max open positions
        if self.open_positions_count >= self.max_open_positions:
            return False, "Max open positions reached"
        
        # Check per-trade risk
        if estimated_risk_usd > self.max_risk_usd_per_trade:
            return False, f"Trade risk ${estimated_risk_usd:.2f} exceeds max ${self.max_risk_usd_per_trade:.2f}"
        
        # Check cooldown
        if self.last_close_time:
            elapsed = (self.tz_helper.now() - self.last_close_time).total_seconds()
            if elapsed < self.cooldown_seconds:
                return False, f"Cooldown active ({int(self.cooldown_seconds - elapsed)}s remaining)"
        
        return True, "OK"
    
    def can_open_positions(self, num_positions, estimated_risk_usd_per_position):
        """Check if we can open N positions."""
        total_risk = num_positions * estimated_risk_usd_per_position
        
        # Check if we have room for N positions
        if self.open_positions_count + num_positions > self.max_open_positions:
            return False, f"Cannot open {num_positions} positions (would exceed max open)"
        
        # Check total risk
        can_trade, reason = self.can_open_trade(total_risk)
        return can_trade, reason
    
    def record_trade_open(self, num_positions):
        """Record that we opened N positions (counts as 1 trade)."""
        self.trades_today += 1
        self.open_positions_count += num_positions
        self.logger.info(f"Trade opened: {num_positions} positions | Total today: {self.trades_today}/{self.max_trades_per_day}")
    
    def record_trade_close(self, num_positions, pnl_usd, r_multiple):
        """Record trade closure."""
        self.open_positions_count -= num_positions
        self.daily_pnl_usd += pnl_usd
        self.daily_pnl_r += r_multiple
        self.last_close_time = self.tz_helper.now()
        
        # Track consecutive losses
        if pnl_usd < 0:
            self.consecutive_losses += 1
        else:
            self.consecutive_losses = 0
        
        self.logger.info(f"Trade closed: PnL=${pnl_usd:.2f} R={r_multiple:.2f} | Daily: ${self.daily_pnl_usd:.2f} R={self.daily_pnl_r:.2f} | Consecutive losses: {self.consecutive_losses}")
    
    def get_status(self):
        """Get current risk status."""
        return {
            'trades_today': self.trades_today,
            'max_trades': self.max_trades_per_day,
            'consecutive_losses': self.consecutive_losses,
            'daily_pnl_usd': self.daily_pnl_usd,
            'daily_pnl_r': self.daily_pnl_r,
            'open_positions': self.open_positions_count
        }
