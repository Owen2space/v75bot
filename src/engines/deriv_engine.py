from src.connectors.deriv_connector import DerivConnector
from src.strategies.v75_strategy import V75Strategy

class DerivEngine:
    """Deriv V75 trading engine."""
    
    def __init__(self, config, risk_manager, tz_helper, logger, paper_mode=True):
        self.config = config
        self.risk_manager = risk_manager
        self.tz_helper = tz_helper
        self.logger = logger
        self.paper_mode = paper_mode
        
        # Initialize connector
        deriv_creds = config.get('deriv_credentials', {})
        self.connector = DerivConnector(deriv_creds, logger, paper_mode)
        
        # Initialize strategies per symbol
        self.strategies = {}
        for symbol, symbol_config in config['deriv']['symbols'].items():
            self.strategies[symbol] = V75Strategy(
                symbol_config,
                config['confidence'],
                logger
            )
        
        # Track positions
        self.positions = {}  # symbol -> list of contract_ids
    
    def start(self):
        """Start Deriv engine."""
        if not self.connector.connect():
            self.logger.error("Failed to connect to Deriv")
            return False
        self.logger.info("Deriv Engine started")
        return True
    
    def stop(self):
        """Stop Deriv engine."""
        self.connector.disconnect()
        self.logger.info("Deriv Engine stopped")
    
    def scan_symbols(self):
        """Scan V75 for signals."""
        candidates = []
        
        for symbol, strategy in self.strategies.items():
            symbol_config = self.config['deriv']['symbols'][symbol]
            
            # V75 is 24/7, no session check needed
            
            # Get candles
            regime_tf = symbol_config['regime_timeframe']
            entry_tf = symbol_config['entry_timeframe']
            
            regime_df = self.connector.get_candles(symbol, regime_tf, 100)
            entry_df = self.connector.get_candles(symbol, entry_tf, 100)
            
            if regime_df.empty or entry_df.empty:
                continue
            
            # Analyze
            signal_type, direction, score, details = strategy.analyze(regime_df, entry_df, symbol)
            
            if signal_type:
                # Calculate levels
                atr = details['atr']
                entry_price = details['close']
                sl, tp1, tp2 = strategy.calculate_levels(direction, entry_price, atr)
                
                # Estimate risk (for V75, stake is fixed)
                stake = symbol_config['lot_size']
                estimated_risk_usd = stake  # Simplified: stake = max loss
                
                # Determine number of positions
                num_positions = 2 if signal_type == 'STRONG' else 1
                
                candidate = {
                    'engine': 'DERIV',
                    'symbol': symbol,
                    'direction': direction,
                    'signal_type': signal_type,
                    'score': score,
                    'entry_price': entry_price,
                    'sl': sl,
                    'tp1': tp1,
                    'tp2': tp2,
                    'atr': atr,
                    'stake': stake,
                    'num_positions': num_positions,
                    'estimated_risk_usd': estimated_risk_usd,
                    'details': details
                }
                
                candidates.append(candidate)
                self.logger.log_signal(symbol, candidate)
        
        return candidates
    
    def execute_trade(self, candidate):
        """Execute a trade from candidate."""
        symbol = candidate['symbol']
        direction = candidate['direction']
        num_positions = candidate['num_positions']
        stake = candidate['stake']
        sl = candidate['sl']
        tp1 = candidate['tp1']
        tp2 = candidate['tp2']
        
        # Check risk
        can_trade, reason = self.risk_manager.can_open_positions(
            num_positions,
            candidate['estimated_risk_usd']
        )
        
        if not can_trade:
            self.logger.warning(f"[{symbol}] Cannot open trade: {reason}")
            return False
        
        # Open positions
        contract_ids = []
        
        for i in range(num_positions):
            tp = tp1 if i == 0 else tp2
            comment = f"{candidate['signal_type']}_{i+1}"
            
            contract_id = self.connector.open_position(
                symbol, direction, stake, sl, tp, comment
            )
            
            if contract_id:
                contract_ids.append(contract_id)
        
        if contract_ids:
            # Record in risk manager
            self.risk_manager.record_trade_open(len(contract_ids))
            
            # Track positions
            if symbol not in self.positions:
                self.positions[symbol] = []
            self.positions[symbol].extend(contract_ids)
            
            # Log entry
            entry_data = {
                'direction': direction,
                'positions_opened': len(contract_ids),
                'confidence_score': candidate['score'],
                'entry_price': candidate['entry_price'],
                'sl': sl,
                'tp1': tp1,
                'tp2': tp2,
                'regime_tf': self.config['deriv']['symbols'][symbol]['regime_timeframe'],
                'entry_tf': self.config['deriv']['symbols'][symbol]['entry_timeframe'],
                **candidate['details']
            }
            self.logger.log_entry(symbol, entry_data)
            
            return True
        
        return False
    
    def manage_positions(self):
        """Manage open positions."""
        # Simplified: In production, implement full position management
        pass
