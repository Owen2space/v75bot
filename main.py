#!/usr/bin/env python3
"""
Main entry point for the scalping trading bot.
"""
import argparse
import time
from src.utils.config_loader import load_config, get_mt5_credentials, get_deriv_credentials
from src.utils.timezone_helper import TimezoneHelper
from src.utils.logger import TradingLogger
from src.risk.risk_manager import RiskManager
from src.engines.mt5_engine import MT5Engine
from src.engines.deriv_engine import DerivEngine

class TradingBot:
    """Main trading bot orchestrator."""
    
    def __init__(self, config_path='config/config.yaml', paper_mode=True):
        # Load configuration
        self.config = load_config(config_path)
        self.config['mt5_credentials'] = get_mt5_credentials()
        self.config['deriv_credentials'] = get_deriv_credentials()
        
        # Initialize components
        self.tz_helper = TimezoneHelper(self.config['timezone'])
        self.logger = TradingLogger()
        self.risk_manager = RiskManager(self.config, self.tz_helper, self.logger)
        
        # Initialize engines
        self.mt5_engine = None
        self.deriv_engine = None
        
        if self.config['mt5']['enabled']:
            self.mt5_engine = MT5Engine(
                self.config, self.risk_manager, self.tz_helper, self.logger, paper_mode
            )
        
        if self.config['deriv']['enabled']:
            self.deriv_engine = DerivEngine(
                self.config, self.risk_manager, self.tz_helper, self.logger, paper_mode
            )
        
        self.running = False
    
    def start(self):
        """Start the trading bot."""
        self.logger.info("=" * 60)
        self.logger.info("Starting Scalping Trading Bot")
        self.logger.info(f"Timezone: {self.config['timezone']}")
        self.logger.info(f"Current time: {self.tz_helper.now()}")
        self.logger.info("=" * 60)
        
        # Track which engines started successfully
        engines_started = []
        
        # Start engines
        if self.mt5_engine:
            if self.mt5_engine.start():
                engines_started.append('MT5')
            else:
                self.logger.error("Failed to start MT5 engine")
                self.mt5_engine = None  # Disable failed engine
        
        if self.deriv_engine:
            if self.deriv_engine.start():
                engines_started.append('Deriv')
            else:
                self.logger.error("Failed to start Deriv engine - continuing without it")
                self.deriv_engine = None  # Disable failed engine
        
        # Check if at least one engine started
        if not engines_started:
            self.logger.error("No engines started successfully")
            return False
        
        self.running = True
        self.logger.info(f"Bot started successfully with engines: {', '.join(engines_started)}")
        return True
    
    def stop(self):
        """Stop the trading bot."""
        self.logger.info("Stopping bot...")
        self.running = False
        
        if self.mt5_engine:
            self.mt5_engine.stop()
        
        if self.deriv_engine:
            self.deriv_engine.stop()
        
        self.logger.info("Bot stopped")
    
    def run(self):
        """Main trading loop."""
        if not self.start():
            return
        
        try:
            while self.running:
                # Check daily reset
                self.risk_manager.check_daily_reset()
                
                # Collect candidates from all engines
                all_candidates = []
                
                if self.mt5_engine:
                    mt5_candidates = self.mt5_engine.scan_symbols()
                    all_candidates.extend(mt5_candidates)
                
                if self.deriv_engine:
                    deriv_candidates = self.deriv_engine.scan_symbols()
                    all_candidates.extend(deriv_candidates)
                
                # Rank candidates by score (highest first)
                all_candidates.sort(key=lambda x: x['score'], reverse=True)
                
                # Track symbols we've already traded to encourage diversity
                symbols_traded_this_scan = set()
                
                # Execute best candidates while respecting limits
                for candidate in all_candidates:
                    # Check if we can still trade
                    status = self.risk_manager.get_status()
                    if status['open_positions'] >= self.config['global_limits']['max_open_positions']:
                        break
                    
                    if status['trades_today'] >= self.config['global_limits']['max_trades_per_day']:
                        break
                    
                    # DIVERSIFICATION: Skip if we already traded this symbol in this scan
                    # (Encourages trading different symbols instead of multiple positions on same symbol)
                    if candidate['symbol'] in symbols_traded_this_scan:
                        continue
                    
                    # Execute trade
                    if candidate['engine'] == 'MT5':
                        success = self.mt5_engine.execute_trade(candidate)
                    else:
                        success = self.deriv_engine.execute_trade(candidate)
                    
                    if success:
                        symbols_traded_this_scan.add(candidate['symbol'])
                        self.logger.info(f"Trade executed: {candidate['symbol']} {candidate['direction']} x1")
                
                # Manage existing positions
                if self.mt5_engine:
                    self.mt5_engine.manage_positions()
                
                if self.deriv_engine:
                    self.deriv_engine.manage_positions()
                
                # Log status
                status = self.risk_manager.get_status()
                self.logger.info(f"Status: Trades={status['trades_today']}/{status['max_trades']} | "
                               f"Open={status['open_positions']} | "
                               f"PnL=${status['daily_pnl_usd']:.2f} R={status['daily_pnl_r']:.2f}")
                
                # Sleep before next iteration
                time.sleep(60)  # Check every minute
        
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        except Exception as e:
            self.logger.error(f"Error in main loop: {e}")
        finally:
            self.stop()

def main():
    parser = argparse.ArgumentParser(description='Scalping Trading Bot')
    parser.add_argument('--mode', choices=['paper', 'live'], default='paper',
                       help='Trading mode (default: paper)')
    parser.add_argument('--config', default='config/config.yaml',
                       help='Path to config file')
    
    args = parser.parse_args()
    
    paper_mode = args.mode == 'paper'
    
    if args.mode == 'live':
        confirm = input("WARNING: Running in LIVE mode. Are you sure? (yes/no): ")
        if confirm.lower() != 'yes':
            print("Aborted.")
            return
    
    bot = TradingBot(config_path=args.config, paper_mode=paper_mode)
    bot.run()

if __name__ == '__main__':
    main()
