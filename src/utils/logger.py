import logging
import csv
import os
from datetime import datetime
from pathlib import Path

class TradingLogger:
    """Comprehensive logging for trading operations."""
    
    def __init__(self, log_dir='logs'):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Setup file logging
        log_file = self.log_dir / f"trading_{datetime.now().strftime('%Y%m%d')}.log"
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('TradingBot')
        
        # CSV journal
        self.journal_file = self.log_dir / f"journal_{datetime.now().strftime('%Y%m%d')}.csv"
        self._init_journal()
    
    def _init_journal(self):
        """Initialize CSV journal with headers."""
        if not self.journal_file.exists():
            with open(self.journal_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'timestamp', 'symbol', 'action', 'direction', 'positions_opened',
                    'confidence_score', 'entry_price', 'sl', 'tp1', 'tp2',
                    'trend_tf', 'entry_tf', 'ema20', 'ema50', 'rsi', 'vwap', 'atr',
                    'spread', 'rules_passed', 'exit_reason', 'pnl', 'r_multiple'
                ])
    
    def log_signal(self, symbol, signal_data):
        """Log signal generation details."""
        self.logger.info(f"[{symbol}] Signal: {signal_data}")
    
    def log_entry(self, symbol, entry_data):
        """Log trade entry to journal."""
        with open(self.journal_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().isoformat(),
                symbol,
                'ENTRY',
                entry_data.get('direction', ''),
                entry_data.get('positions_opened', 1),
                entry_data.get('confidence_score', 0),
                entry_data.get('entry_price', 0),
                entry_data.get('sl', 0),
                entry_data.get('tp1', 0),
                entry_data.get('tp2', 0),
                entry_data.get('trend_tf', ''),
                entry_data.get('entry_tf', ''),
                entry_data.get('ema20', 0),
                entry_data.get('ema50', 0),
                entry_data.get('rsi', 0),
                entry_data.get('vwap', 0),
                entry_data.get('atr', 0),
                entry_data.get('spread', 0),
                entry_data.get('rules_passed', ''),
                '',
                0,
                0
            ])
        self.logger.info(f"[{symbol}] Entry logged: {entry_data.get('direction')} x{entry_data.get('positions_opened')}")
    
    def log_exit(self, symbol, exit_data):
        """Log trade exit to journal."""
        with open(self.journal_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().isoformat(),
                symbol,
                'EXIT',
                exit_data.get('direction', ''),
                exit_data.get('positions_closed', 1),
                0,
                exit_data.get('exit_price', 0),
                0, 0, 0, '', '', 0, 0, 0, 0, 0, 0, '',
                exit_data.get('reason', ''),
                exit_data.get('pnl', 0),
                exit_data.get('r_multiple', 0)
            ])
        self.logger.info(f"[{symbol}] Exit logged: {exit_data.get('reason')} PnL={exit_data.get('pnl', 0):.2f}")
    
    def log_risk_limit(self, limit_type, details):
        """Log risk limit violations."""
        self.logger.warning(f"Risk limit hit: {limit_type} - {details}")
    
    def info(self, message):
        self.logger.info(message)
    
    def warning(self, message):
        self.logger.warning(message)
    
    def error(self, message):
        self.logger.error(message)
