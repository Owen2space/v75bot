from src.connectors.mt5_connector import MT5Connector
from src.strategies.forex_strategy import ForexStrategy
from src.strategies.eurusd_strategy import EURUSDStrategy
from src.strategies.eurjpy_strategy import EURJPYStrategy

class MT5Engine:
    """MT5 Forex/CFD trading engine."""
    
    def __init__(self, config, risk_manager, tz_helper, logger, paper_mode=True):
        self.config = config
        self.risk_manager = risk_manager
        self.tz_helper = tz_helper
        self.logger = logger
        self.paper_mode = paper_mode
        
        # Initialize connector
        mt5_creds = config.get('mt5_credentials', {})
        self.connector = MT5Connector(mt5_creds, logger, paper_mode)
        
        # Initialize strategies per symbol with custom strategies
        self.strategies = {}
        for symbol, symbol_config in config['mt5']['symbols'].items():
            if symbol == 'EURUSD':
                # Custom mean reversion strategy for EURUSD
                self.strategies[symbol] = EURUSDStrategy(
                    symbol_config,
                    config['confidence'],
                    logger
                )
            elif symbol == 'EURJPY':
                # Custom trend following strategy for EURJPY
                self.strategies[symbol] = EURJPYStrategy(
                    symbol_config,
                    config['confidence'],
                    logger
                )
            else:
                # Use default forex strategy for winners (GBPJPY, USDJPY, V75)
                self.strategies[symbol] = ForexStrategy(
                    symbol_config,
                    config['confidence'],
                    logger
                )
        
        # Track positions per symbol
        self.positions = {}  # symbol -> list of position_ids
    
    def start(self):
        """Start MT5 engine."""
        if not self.connector.connect():
            self.logger.error("Failed to connect to MT5")
            return False
        self.logger.info("MT5 Engine started")
        return True
    
    def stop(self):
        """Stop MT5 engine."""
        self.connector.disconnect()
        self.logger.info("MT5 Engine stopped")
    
    def scan_symbols(self):
        """Scan all MT5 symbols for signals."""
        candidates = []
        
        for symbol, strategy in self.strategies.items():
            symbol_config = self.config['mt5']['symbols'][symbol]
            
            # Check session
            if not self.tz_helper.is_in_session(symbol_config.get('sessions', [])):
                continue
            
            # Get candles
            trend_tf = symbol_config['trend_timeframe']
            entry_tf = symbol_config['entry_timeframe']
            
            trend_df = self.connector.get_candles(symbol, trend_tf, 100)
            entry_df = self.connector.get_candles(symbol, entry_tf, 100)
            
            if trend_df.empty or entry_df.empty:
                continue
            
            # Analyze
            signal_type, direction, score, details = strategy.analyze(trend_df, entry_df, symbol)
            
            if signal_type:
                # Calculate levels
                atr = details['atr']
                entry_price = details['close']
                sl, tp1, tp2 = strategy.calculate_levels(direction, entry_price, atr)
                
                # Estimate risk
                sl_distance = abs(entry_price - sl)
                lot_size = symbol_config['lot_size']
                
                # Rough USD risk estimation (simplified)
                point_value = 0.01 if 'JPY' in symbol else 1.0
                if symbol == 'XAUUSD':
                    point_value = 0.01
                
                estimated_risk_usd = sl_distance * lot_size * point_value * 100
                
                # Determine number of positions
                num_positions = 2 if signal_type == 'STRONG' else 1
                
                candidate = {
                    'engine': 'MT5',
                    'symbol': symbol,
                    'direction': direction,
                    'signal_type': signal_type,
                    'score': score,
                    'entry_price': entry_price,
                    'sl': sl,
                    'tp1': tp1,
                    'tp2': tp2,
                    'atr': atr,
                    'lot_size': lot_size,
                    'num_positions': num_positions,
                    'estimated_risk_usd': estimated_risk_usd,
                    'details': details
                }
                
                candidates.append(candidate)
                self.logger.log_signal(symbol, candidate)
        
        return candidates
    
    def execute_trade(self, candidate):
        """Execute a trade from candidate - CONSERVATIVE: One position at a time."""
        symbol = candidate['symbol']
        direction = candidate['direction']
        lot_size = candidate['lot_size']
        sl = candidate['sl']
        tp1 = candidate['tp1']
        tp2 = candidate['tp2']
        
        # ALWAYS open just 1 position (conservative approach)
        # Use TP1 for first position (closer target, higher win rate)
        num_positions = 1
        tp = tp1
        
        # Check risk for 1 position
        can_trade, reason = self.risk_manager.can_open_positions(
            num_positions,
            candidate['estimated_risk_usd']
        )
        
        if not can_trade:
            self.logger.warning(f"[{symbol}] Cannot open trade: {reason}")
            return False
        
        # Open single position
        comment = f"{candidate['signal_type']}_1"
        pos_id = self.connector.open_position(
            symbol, direction, lot_size, sl, tp, comment
        )
        
        if pos_id:
            # Record in risk manager (1 position = 1 trade)
            self.risk_manager.record_trade_open(1)
            
            # Track position
            if symbol not in self.positions:
                self.positions[symbol] = []
            self.positions[symbol].append(pos_id)
            
            # Log entry
            entry_data = {
                'direction': direction,
                'positions_opened': 1,
                'confidence_score': candidate['score'],
                'entry_price': candidate['entry_price'],
                'sl': sl,
                'tp1': tp1,
                'tp2': tp2,
                'trend_tf': self.config['mt5']['symbols'][symbol]['trend_timeframe'],
                'entry_tf': self.config['mt5']['symbols'][symbol]['entry_timeframe'],
                **candidate['details']
            }
            self.logger.log_entry(symbol, entry_data)
            
            return True
        
        return False
    
    def manage_positions(self):
        """Manage open positions - check if they're still open and sync with risk manager."""
        if not self.positions:
            return
        
        # Get actual open positions from MT5
        actual_open = self.connector.get_open_positions()
        
        # Extract position IDs based on mode (paper vs live)
        actual_open_ids = set()
        if actual_open:
            for pos in actual_open:
                if self.paper_mode:
                    # Paper mode: positions are dicts with 'id' key
                    actual_open_ids.add(pos['id'])
                else:
                    # Live mode: positions are MT5 objects with 'ticket' attribute
                    actual_open_ids.add(pos.ticket)
        
        # Check each tracked position
        for symbol in list(self.positions.keys()):
            closed_positions = []
            
            for pos_id in self.positions[symbol]:
                if pos_id not in actual_open_ids:
                    # Position closed!
                    closed_positions.append(pos_id)
                    
                    # Get position history to calculate P&L
                    # For now, just notify that it closed
                    self.logger.info(f"[{symbol}] Position {pos_id} closed")
                    
                    # Update risk manager
                    self.risk_manager.record_trade_close(
                        num_positions=1,
                        pnl_usd=0.0,  # TODO: Get actual P&L from history
                        r_multiple=0.0
                    )
            
            # Remove closed positions from tracking
            for pos_id in closed_positions:
                self.positions[symbol].remove(pos_id)
            
            # Clean up empty symbol lists
            if not self.positions[symbol]:
                del self.positions[symbol]
