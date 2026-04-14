import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime

class MT5Connector:
    """MetaTrader 5 connector for Forex/CFD trading."""
    
    def __init__(self, credentials, logger, paper_mode=True):
        self.credentials = credentials
        self.logger = logger
        self.paper_mode = paper_mode
        self.connected = False
        self.paper_positions = {}  # symbol -> list of positions
    
    def connect(self):
        """Connect to MT5 terminal."""
        if self.paper_mode:
            self.logger.info("MT5: Running in PAPER mode")
            self.connected = True
            return True
        
        if not mt5.initialize():
            self.logger.error(f"MT5 initialize failed: {mt5.last_error()}")
            return False
        
        login = self.credentials['login']
        password = self.credentials['password']
        server = self.credentials['server']
        
        if not mt5.login(login, password, server):
            self.logger.error(f"MT5 login failed: {mt5.last_error()}")
            mt5.shutdown()
            return False
        
        self.connected = True
        self.logger.info(f"MT5 connected: {mt5.account_info()}")
        return True
    
    def disconnect(self):
        """Disconnect from MT5."""
        if not self.paper_mode and self.connected:
            mt5.shutdown()
        self.connected = False
        self.logger.info("MT5 disconnected")
    
    def get_candles(self, symbol, timeframe, count=100):
        """Fetch candle data."""
        if self.paper_mode:
            # In paper mode, still fetch REAL market data from MT5
            # We just don't execute real trades
            return self._get_real_candles(symbol, timeframe, count)
        
        return self._get_real_candles(symbol, timeframe, count)
    
    def _get_real_candles(self, symbol, timeframe, count):
        """Get real candle data from MT5."""
        tf_map = {
            'M1': mt5.TIMEFRAME_M1,
            'M5': mt5.TIMEFRAME_M5,
            'M15': mt5.TIMEFRAME_M15,
            'M30': mt5.TIMEFRAME_M30,
            'H1': mt5.TIMEFRAME_H1
        }
        
        mt5_tf = tf_map.get(timeframe, mt5.TIMEFRAME_M5)
        rates = mt5.copy_rates_from_pos(symbol, mt5_tf, 0, count)
        
        if rates is None or len(rates) == 0:
            self.logger.error(f"Failed to get candles for {symbol}: {mt5.last_error()}")
            return pd.DataFrame()
        
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.rename(columns={'tick_volume': 'volume'}, inplace=True)
        
        # Get current spread
        tick = mt5.symbol_info_tick(symbol)
        if tick:
            df['spread'] = tick.ask - tick.bid
        else:
            df['spread'] = 0
        
        return df[['time', 'open', 'high', 'low', 'close', 'volume', 'spread']]
    
    def _generate_dummy_candles(self, symbol, count):
        """Generate dummy candles for paper mode."""
        import numpy as np
        dates = pd.date_range(end=datetime.now(), periods=count, freq='5min')
        base_price = 1.1000 if 'USD' in symbol else 2000.0
        
        df = pd.DataFrame({
            'time': dates,
            'open': base_price + np.random.randn(count) * 0.01,
            'high': base_price + np.random.randn(count) * 0.01 + 0.005,
            'low': base_price + np.random.randn(count) * 0.01 - 0.005,
            'close': base_price + np.random.randn(count) * 0.01,
            'volume': np.random.randint(100, 1000, count),
            'spread': 0.0002
        })
        return df
    
    def get_current_price(self, symbol):
        """Get current bid/ask prices."""
        # Always get real prices from MT5, even in paper mode
        if not mt5.initialize():
            self.logger.error("MT5 not initialized for price fetch")
            return None, None
        
        # Ensure we're logged in
        if not self.paper_mode:
            # Already logged in from connect()
            pass
        else:
            # Paper mode: connect temporarily for price data
            login = self.credentials.get('login')
            password = self.credentials.get('password')
            server = self.credentials.get('server')
            if login and password and server:
                mt5.login(int(login), password, server)
        
        # Enable symbol if needed
        mt5.symbol_select(symbol, True)
        
        tick = mt5.symbol_info_tick(symbol)
        if tick:
            return tick.bid, tick.ask
        return None, None
    
    def open_position(self, symbol, direction, lot_size, sl, tp, comment=""):
        """Open a position."""
        if self.paper_mode:
            return self._paper_open_position(symbol, direction, lot_size, sl, tp, comment)
        
        order_type = mt5.ORDER_TYPE_BUY if direction == 'LONG' else mt5.ORDER_TYPE_SELL
        tick = mt5.symbol_info_tick(symbol)
        if not tick:
            self.logger.error(f"Failed to get tick for {symbol}")
            return None
            
        price = tick.ask if direction == 'LONG' else tick.bid
        
        # Get symbol info to determine filling mode
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            self.logger.error(f"Failed to get symbol info for {symbol}")
            return None
        
        # Determine appropriate filling mode
        filling_type = symbol_info.filling_mode
        if filling_type & 1:  # FOK supported
            filling_mode = mt5.ORDER_FILLING_FOK
        elif filling_type & 2:  # IOC supported
            filling_mode = mt5.ORDER_FILLING_IOC
        else:  # Return (default)
            filling_mode = mt5.ORDER_FILLING_RETURN
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": lot_size,
            "type": order_type,
            "price": price,
            "sl": sl,
            "tp": tp,
            "deviation": 20,
            "magic": 234000,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": filling_mode,
        }
        
        result = mt5.order_send(request)
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            self.logger.error(f"Order failed: {result.comment}")
            return None
        
        self.logger.info(f"Position opened: {symbol} {direction} {lot_size} lots @ {price}")
        return result.order
    
    def _paper_open_position(self, symbol, direction, lot_size, sl, tp, comment):
        """Simulate opening position in paper mode."""
        price, _ = self.get_current_price(symbol)
        position_id = f"paper_{symbol}_{datetime.now().timestamp()}"
        
        position = {
            'id': position_id,
            'symbol': symbol,
            'direction': direction,
            'lot_size': lot_size,
            'entry_price': price,
            'sl': sl,
            'tp': tp,
            'comment': comment,
            'open_time': datetime.now()
        }
        
        if symbol not in self.paper_positions:
            self.paper_positions[symbol] = []
        self.paper_positions[symbol].append(position)
        
        self.logger.info(f"[PAPER] Position opened: {symbol} {direction} {lot_size} @ {price}")
        return position_id
    
    def close_position(self, position_id, symbol):
        """Close a position."""
        if self.paper_mode:
            return self._paper_close_position(position_id, symbol)
        
        # Live MT5 close logic
        positions = mt5.positions_get(symbol=symbol)
        for pos in positions:
            if pos.ticket == position_id:
                order_type = mt5.ORDER_TYPE_SELL if pos.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
                tick = mt5.symbol_info_tick(symbol)
                if not tick:
                    self.logger.error(f"Failed to get tick for {symbol}")
                    return False
                    
                price = tick.bid if pos.type == mt5.ORDER_TYPE_BUY else tick.ask
                
                # Get symbol info to determine filling mode
                symbol_info = mt5.symbol_info(symbol)
                if symbol_info is None:
                    self.logger.error(f"Failed to get symbol info for {symbol}")
                    return False
                
                # Determine appropriate filling mode
                filling_type = symbol_info.filling_mode
                if filling_type & 1:
                    filling_mode = mt5.ORDER_FILLING_FOK
                elif filling_type & 2:
                    filling_mode = mt5.ORDER_FILLING_IOC
                else:
                    filling_mode = mt5.ORDER_FILLING_RETURN
                
                request = {
                    "action": mt5.TRADE_ACTION_DEAL,
                    "symbol": symbol,
                    "volume": pos.volume,
                    "type": order_type,
                    "position": pos.ticket,
                    "price": price,
                    "deviation": 20,
                    "magic": 234000,
                    "comment": "close",
                    "type_time": mt5.ORDER_TIME_GTC,
                    "type_filling": filling_mode,
                }
                
                result = mt5.order_send(request)
                if result.retcode == mt5.TRADE_RETCODE_DONE:
                    self.logger.info(f"Position closed: {position_id}")
                    return True
        return False
    
    def _paper_close_position(self, position_id, symbol):
        """Simulate closing position in paper mode."""
        if symbol in self.paper_positions:
            self.paper_positions[symbol] = [p for p in self.paper_positions[symbol] if p['id'] != position_id]
            self.logger.info(f"[PAPER] Position closed: {position_id}")
            return True
        return False
    
    def get_open_positions(self, symbol=None):
        """Get open positions."""
        if self.paper_mode:
            if symbol:
                return self.paper_positions.get(symbol, [])
            return [p for positions in self.paper_positions.values() for p in positions]
        
        positions = mt5.positions_get(symbol=symbol) if symbol else mt5.positions_get()
        return list(positions) if positions else []
