"""
Modern Web UI for V75 Trading Bot
Flask-based dashboard with real-time updates
"""
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import MetaTrader5 as mt5
import yaml
import os
import sys
from datetime import datetime, timedelta
import pandas as pd
import json

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import logging

app = Flask(__name__)
app.config['SECRET_KEY'] = 'v75-trading-bot-secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# Setup simple logger for UI
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ui")

# Global state
bot_status = {
    'running': False,
    'connected': False,
    'last_update': None,
    'account_balance': 0,
    'account_equity': 0,
    'daily_pnl': 0,
    'total_trades_today': 0,
    'open_positions': 0,
    'win_rate': 0,
    'profit_factor': 0
}

def load_config():
    """Load bot configuration"""
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'config_v75_only.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def get_mt5_status():
    """Get MT5 connection status and account info"""
    try:
        if not mt5.initialize():
            return {'connected': False, 'error': 'MT5 not initialized'}
        
        account_info = mt5.account_info()
        if account_info is None:
            return {'connected': False, 'error': 'No account info'}
        
        return {
            'connected': True,
            'balance': account_info.balance,
            'equity': account_info.equity,
            'margin': account_info.margin,
            'free_margin': account_info.margin_free,
            'profit': account_info.profit
        }
    except Exception as e:
        return {'connected': False, 'error': str(e)}

def get_open_positions():
    """Get all open positions"""
    try:
        positions = mt5.positions_get(symbol="Volatility 75 Index")
        if positions is None:
            return []
        
        result = []
        for pos in positions:
            result.append({
                'ticket': pos.ticket,
                'symbol': pos.symbol,
                'type': 'BUY' if pos.type == 0 else 'SELL',
                'volume': pos.volume,
                'open_price': pos.price_open,
                'current_price': pos.price_current,
                'sl': pos.sl,
                'tp': pos.tp,
                'profit': pos.profit,
                'open_time': datetime.fromtimestamp(pos.time).strftime('%Y-%m-%d %H:%M:%S')
            })
        return result
    except Exception as e:
        logger.error(f"Error getting positions: {e}")
        return []

def get_trade_history(days=1):
    """Get trade history for the last N days"""
    try:
        from_date = datetime.now() - timedelta(days=days)
        deals = mt5.history_deals_get(from_date, datetime.now())
        
        if deals is None or len(deals) == 0:
            return []
        
        result = []
        for deal in deals:
            if deal.entry == 1:  # Entry deals only
                result.append({
                    'ticket': deal.ticket,
                    'time': datetime.fromtimestamp(deal.time).strftime('%Y-%m-%d %H:%M:%S'),
                    'type': 'BUY' if deal.type == 0 else 'SELL',
                    'volume': deal.volume,
                    'price': deal.price,
                    'profit': deal.profit,
                    'symbol': deal.symbol
                })
        return result
    except Exception as e:
        logger.error(f"Error getting history: {e}")
        return []

def calculate_stats():
    """Calculate trading statistics"""
    try:
        history = get_trade_history(days=30)
        if not history:
            return {'win_rate': 0, 'profit_factor': 0, 'total_trades': 0}
        
        wins = [t for t in history if t['profit'] > 0]
        losses = [t for t in history if t['profit'] < 0]
        
        win_rate = (len(wins) / len(history) * 100) if history else 0
        
        total_wins = sum(t['profit'] for t in wins)
        total_losses = abs(sum(t['profit'] for t in losses))
        profit_factor = (total_wins / total_losses) if total_losses > 0 else 0
        
        return {
            'win_rate': round(win_rate, 1),
            'profit_factor': round(profit_factor, 2),
            'total_trades': len(history),
            'wins': len(wins),
            'losses': len(losses)
        }
    except Exception as e:
        logger.error(f"Error calculating stats: {e}")
        return {'win_rate': 0, 'profit_factor': 0, 'total_trades': 0}

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/status')
def api_status():
    """Get current bot status"""
    mt5_status = get_mt5_status()
    stats = calculate_stats()
    positions = get_open_positions()
    
    return jsonify({
        'bot_running': bot_status['running'],
        'mt5_connected': mt5_status.get('connected', False),
        'balance': mt5_status.get('balance', 0),
        'equity': mt5_status.get('equity', 0),
        'profit': mt5_status.get('profit', 0),
        'open_positions': len(positions),
        'win_rate': stats['win_rate'],
        'profit_factor': stats['profit_factor'],
        'total_trades': stats['total_trades'],
        'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })

@app.route('/api/positions')
def api_positions():
    """Get open positions"""
    return jsonify(get_open_positions())

@app.route('/api/history')
def api_history():
    """Get trade history"""
    days = request.args.get('days', 7, type=int)
    return jsonify(get_trade_history(days))

@app.route('/api/config')
def api_config():
    """Get bot configuration"""
    config = load_config()
    return jsonify(config)

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    emit('status', {'message': 'Connected to V75 Trading Bot'})
    logger.info("Client connected to WebSocket")

@socketio.on('start_bot')
def handle_start_bot():
    """Start the trading bot"""
    bot_status['running'] = True
    emit('bot_status', {'running': True, 'message': 'Bot started'})
    logger.info("Bot started via UI")

@socketio.on('stop_bot')
def handle_stop_bot():
    """Stop the trading bot"""
    bot_status['running'] = False
    emit('bot_status', {'running': False, 'message': 'Bot stopped'})
    logger.info("Bot stopped via UI")

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
