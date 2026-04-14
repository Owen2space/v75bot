import json
import websocket
import threading
import time
import pandas as pd
from datetime import datetime, timedelta

class DerivConnector:
    """Deriv WebSocket API connector for V75 trading."""
    
    def __init__(self, credentials, logger, paper_mode=True):
        self.credentials = credentials
        self.logger = logger
        self.paper_mode = paper_mode
        
        self.ws = None
        self.connected = False
        self.authorized = False
        self.req_id = 1
        self.responses = {}
        self.paper_positions = []
        
        self.app_id = credentials['app_id']
        self.api_token = credentials['api_token']
        self.ws_url = f"wss://ws.derivws.com/websockets/v3?app_id={self.app_id}"
    
    def connect(self):
        """Connect to Deriv WebSocket API."""
        if self.paper_mode:
            self.logger.info("Deriv: Running in PAPER mode")
            self.connected = True
            return True
        
        try:
            self.ws = websocket.WebSocketApp(
                self.ws_url,
                on_open=self._on_open,
                on_message=self._on_message,
                on_error=self._on_error,
                on_close=self._on_close
            )
            
            # Run WebSocket in separate thread
            ws_thread = threading.Thread(target=self.ws.run_forever)
            ws_thread.daemon = True
            ws_thread.start()
            
            # Wait for connection
            timeout = 10
            start = time.time()
            while not self.connected and time.time() - start < timeout:
                time.sleep(0.1)
            
            if not self.connected:
                self.logger.error("Deriv connection timeout")
                return False
            
            # Authorize
            self._authorize()
            
            return self.authorized
        
        except Exception as e:
            self.logger.error(f"Deriv connection error: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from Deriv."""
        if self.ws:
            self.ws.close()
        self.connected = False
        self.authorized = False
        self.logger.info("Deriv disconnected")
    
    def _on_open(self, ws):
        """WebSocket opened."""
        self.connected = True
        self.logger.info("Deriv WebSocket connected")
    
    def _on_message(self, ws, message):
        """Handle incoming messages."""
        try:
            data = json.loads(message)
            
            # Handle authorization response
            if 'authorize' in data:
                if 'error' in data:
                    self.logger.error(f"Deriv auth error: {data['error']}")
                    self.authorized = False
                else:
                    self.authorized = True
                    self.logger.info("Deriv authorized")
            
            # Store response by req_id
            if 'req_id' in data:
                self.responses[data['req_id']] = data
        
        except Exception as e:
            self.logger.error(f"Deriv message error: {e}")
    
    def _on_error(self, ws, error):
        """WebSocket error."""
        self.logger.error(f"Deriv WebSocket error: {error}")
    
    def _on_close(self, ws, close_status_code, close_msg):
        """WebSocket closed."""
        self.connected = False
        self.logger.info("Deriv WebSocket closed")
    
    def _authorize(self):
        """Authorize with API token."""
        auth_msg = {
            "authorize": self.api_token,
            "req_id": self._get_req_id()
        }
        self.ws.send(json.dumps(auth_msg))
        
        # Wait for auth response
        time.sleep(2)
    
    def _get_req_id(self):
        """Get next request ID."""
        req_id = self.req_id
        self.req_id += 1
        return req_id
    
    def get_candles(self, symbol, timeframe, count=100):
        """Fetch candle data for V75."""
        if self.paper_mode:
            return self._generate_dummy_candles(count)
        
        # Map timeframe to Deriv granularity
        granularity_map = {
            'M1': 60,
            'M5': 300,
            'M15': 900,
            'M30': 1800,
            'H1': 3600
        }
        
        granularity = granularity_map.get(timeframe, 60)
        
        # Request ticks history
        req_id = self._get_req_id()
        request = {
            "ticks_history": symbol,
            "adjust_start_time": 1,
            "count": count,
            "end": "latest",
            "granularity": granularity,
            "style": "candles",
            "req_id": req_id
        }
        
        self.ws.send(json.dumps(request))
        
        # Wait for response
        timeout = 5
        start = time.time()
        while req_id not in self.responses and time.time() - start < timeout:
            time.sleep(0.1)
        
        if req_id not in self.responses:
            self.logger.error(f"Timeout getting candles for {symbol}")
            return pd.DataFrame()
        
        response = self.responses.pop(req_id)
        
        if 'error' in response:
            self.logger.error(f"Error getting candles: {response['error']}")
            return pd.DataFrame()
        
        # Parse candles
        candles = response.get('candles', [])
        df = pd.DataFrame(candles)
        
        if df.empty:
            return df
        
        df['time'] = pd.to_datetime(df['epoch'], unit='s')
        df.rename(columns={'open': 'open', 'high': 'high', 'low': 'low', 'close': 'close'}, inplace=True)
        df['volume'] = 0  # V75 doesn't have volume
        
        return df[['time', 'open', 'high', 'low', 'close', 'volume']]
    
    def _generate_dummy_candles(self, count):
        """Generate dummy V75 candles for paper mode."""
        import numpy as np
        dates = pd.date_range(end=datetime.now(), periods=count, freq='1min')
        base_price = 5000.0
        
        df = pd.DataFrame({
            'time': dates,
            'open': base_price + np.random.randn(count) * 50,
            'high': base_price + np.random.randn(count) * 50 + 25,
            'low': base_price + np.random.randn(count) * 50 - 25,
            'close': base_price + np.random.randn(count) * 50,
            'volume': 0
        })
        return df
    
    def get_current_price(self, symbol):
        """Get current price for V75."""
        if self.paper_mode:
            df = self._generate_dummy_candles(1)
            price = df.iloc[0]['close']
            return price, price
        
        req_id = self._get_req_id()
        request = {
            "ticks": symbol,
            "subscribe": 0,
            "req_id": req_id
        }
        
        self.ws.send(json.dumps(request))
        
        timeout = 5
        start = time.time()
        while req_id not in self.responses and time.time() - start < timeout:
            time.sleep(0.1)
        
        if req_id in self.responses:
            response = self.responses.pop(req_id)
            if 'tick' in response:
                price = response['tick']['quote']
                return price, price
        
        return None, None
    
    def open_position(self, symbol, direction, stake, sl, tp, comment=""):
        """Open a position (buy contract) on Deriv."""
        if self.paper_mode:
            return self._paper_open_position(symbol, direction, stake, sl, tp, comment)
        
        # Deriv uses "proposal" then "buy"
        contract_type = "CALL" if direction == "LONG" else "PUT"
        
        # Get proposal
        req_id = self._get_req_id()
        proposal = {
            "proposal": 1,
            "amount": stake,
            "basis": "stake",
            "contract_type": contract_type,
            "currency": "USD",
            "duration": 5,
            "duration_unit": "m",
            "symbol": symbol,
            "req_id": req_id
        }
        
        self.ws.send(json.dumps(proposal))
        
        # Wait for proposal
        timeout = 5
        start = time.time()
        while req_id not in self.responses and time.time() - start < timeout:
            time.sleep(0.1)
        
        if req_id not in self.responses:
            self.logger.error("Proposal timeout")
            return None
        
        proposal_response = self.responses.pop(req_id)
        
        if 'error' in proposal_response:
            self.logger.error(f"Proposal error: {proposal_response['error']}")
            return None
        
        proposal_id = proposal_response['proposal']['id']
        
        # Buy contract
        req_id = self._get_req_id()
        buy_request = {
            "buy": proposal_id,
            "price": stake,
            "req_id": req_id
        }
        
        self.ws.send(json.dumps(buy_request))
        
        # Wait for buy response
        start = time.time()
        while req_id not in self.responses and time.time() - start < timeout:
            time.sleep(0.1)
        
        if req_id not in self.responses:
            self.logger.error("Buy timeout")
            return None
        
        buy_response = self.responses.pop(req_id)
        
        if 'error' in buy_response:
            self.logger.error(f"Buy error: {buy_response['error']}")
            return None
        
        contract_id = buy_response['buy']['contract_id']
        self.logger.info(f"Deriv position opened: {symbol} {direction} stake={stake}")
        return contract_id
    
    def _paper_open_position(self, symbol, direction, stake, sl, tp, comment):
        """Simulate opening position in paper mode."""
        price, _ = self.get_current_price(symbol)
        position_id = f"paper_deriv_{datetime.now().timestamp()}"
        
        position = {
            'id': position_id,
            'symbol': symbol,
            'direction': direction,
            'stake': stake,
            'entry_price': price,
            'sl': sl,
            'tp': tp,
            'comment': comment,
            'open_time': datetime.now()
        }
        
        self.paper_positions.append(position)
        self.logger.info(f"[PAPER] Deriv position opened: {symbol} {direction} stake={stake} @ {price}")
        return position_id
    
    def close_position(self, contract_id):
        """Close/sell a contract."""
        if self.paper_mode:
            return self._paper_close_position(contract_id)
        
        req_id = self._get_req_id()
        sell_request = {
            "sell": contract_id,
            "price": 0,
            "req_id": req_id
        }
        
        self.ws.send(json.dumps(sell_request))
        
        timeout = 5
        start = time.time()
        while req_id not in self.responses and time.time() - start < timeout:
            time.sleep(0.1)
        
        if req_id in self.responses:
            response = self.responses.pop(req_id)
            if 'error' not in response:
                self.logger.info(f"Deriv position closed: {contract_id}")
                return True
        
        return False
    
    def _paper_close_position(self, position_id):
        """Simulate closing position in paper mode."""
        self.paper_positions = [p for p in self.paper_positions if p['id'] != position_id]
        self.logger.info(f"[PAPER] Deriv position closed: {position_id}")
        return True
    
    def get_open_positions(self):
        """Get open contracts."""
        if self.paper_mode:
            return self.paper_positions
        
        req_id = self._get_req_id()
        request = {
            "portfolio": 1,
            "req_id": req_id
        }
        
        self.ws.send(json.dumps(request))
        
        timeout = 5
        start = time.time()
        while req_id not in self.responses and time.time() - start < timeout:
            time.sleep(0.1)
        
        if req_id in self.responses:
            response = self.responses.pop(req_id)
            if 'portfolio' in response:
                return response['portfolio']['contracts']
        
        return []
