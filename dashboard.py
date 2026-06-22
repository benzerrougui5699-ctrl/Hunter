"""
BingX Trading Dashboard - Web Interface
Real-time market monitoring and trading control panel
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import ccxt
import json
import threading
import time
from datetime import datetime, timedelta
from collections import deque
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Global state
market_data = {}
price_history = {}
trades_history = []
bot_status = {
    'running': False,
    'symbol': 'BTC/USDT',
    'strategy': 'sma',
    'balance': 10000,
    'position': None
}

# Initialize BingX
exchange = ccxt.bingx({
    'enableRateLimit': True,
    'timeout': 30000,
})


class DashboardDataCollector(threading.Thread):
    """Background thread to collect market data"""
    
    def __init__(self):
        super().__init__()
        self.daemon = True
        self.running = True
        self.symbols = ['BTC/USDT', 'ETH/USDT', 'BNB/USDT', 'SOL/USDT', 'XRP/USDT']
    
    def run(self):
        """Continuously fetch market data"""
        while self.running:
            try:
                for symbol in self.symbols:
                    try:
                        ticker = exchange.fetch_ticker(symbol)
                        
                        if symbol not in price_history:
                            price_history[symbol] = deque(maxlen=100)
                        
                        price_history[symbol].append({
                            'price': ticker['last'],
                            'timestamp': datetime.now().isoformat(),
                            'bid': ticker['bid'],
                            'ask': ticker['ask']
                        })
                        
                        market_data[symbol] = {
                            'price': ticker['last'],
                            'bid': ticker['bid'],
                            'ask': ticker['ask'],
                            'high_24h': ticker.get('high', 0),
                            'low_24h': ticker.get('low', 0),
                            'volume': ticker.get('quoteVolume', 0),
                            'change_24h': ticker.get('percentage', 0),
                            'timestamp': datetime.now().isoformat()
                        }
                        
                        time.sleep(0.1)
                    except Exception as e:
                        logger.warning(f"Error fetching {symbol}: {e}")
                
                time.sleep(5)  # Update every 5 seconds
            except Exception as e:
                logger.error(f"Data collection error: {e}")
                time.sleep(5)


# ==================== API ENDPOINTS ====================

@app.route('/')
def dashboard():
    """Serve dashboard HTML"""
    return render_template('dashboard.html')


@app.route('/api/markets', methods=['GET'])
def get_markets():
    """Get all market data"""
    return jsonify(market_data)


@app.route('/api/market/<symbol>', methods=['GET'])
def get_market(symbol):
    """Get specific market data"""
    symbol = symbol.upper()
    
    if symbol not in market_data:
        return jsonify({'error': 'Symbol not found'}), 404
    
    return jsonify({
        'symbol': symbol,
        'data': market_data[symbol],
        'history': list(price_history.get(symbol, []))
    })


@app.route('/api/price-history/<symbol>', methods=['GET'])
def get_price_history(symbol):
    """Get price history for chart"""
    symbol = symbol.upper()
    
    if symbol not in price_history:
        return jsonify({'error': 'No data available'}), 404
    
    history = list(price_history[symbol])
    return jsonify({
        'symbol': symbol,
        'prices': [h['price'] for h in history],
        'timestamps': [h['timestamp'] for h in history],
        'history': history
    })


@app.route('/api/bot/status', methods=['GET'])
def get_bot_status():
    """Get bot status"""
    return jsonify(bot_status)


@app.route('/api/bot/start', methods=['POST'])
def start_bot():
    """Start trading bot"""
    data = request.json
    
    bot_status['running'] = True
    bot_status['symbol'] = data.get('symbol', 'BTC/USDT')
    bot_status['strategy'] = data.get('strategy', 'sma')
    bot_status['balance'] = data.get('balance', 10000)
    
    logger.info(f"Bot started: {bot_status['symbol']} with {bot_status['strategy']}")
    
    return jsonify({'success': True, 'message': 'Bot started', 'status': bot_status})


@app.route('/api/bot/stop', methods=['POST'])
def stop_bot():
    """Stop trading bot"""
    bot_status['running'] = False
    logger.info("Bot stopped")
    
    return jsonify({'success': True, 'message': 'Bot stopped', 'status': bot_status})


@app.route('/api/bot/position', methods=['POST'])
def set_position():
    """Set trading position"""
    data = request.json
    
    bot_status['position'] = {
        'type': data.get('type', 'BUY'),
        'price': data.get('price', 0),
        'amount': data.get('amount', 0),
        'time': datetime.now().isoformat()
    }
    
    return jsonify({'success': True, 'position': bot_status['position']})


@app.route('/api/trades', methods=['GET'])
def get_trades():
    """Get trade history"""
    return jsonify(trades_history)


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get trading statistics"""
    if not trades_history:
        return jsonify({
            'total_trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'win_rate': 0,
            'total_profit': 0
        })
    
    winning = len([t for t in trades_history if t.get('profit', 0) > 0])
    losing = len([t for t in trades_history if t.get('profit', 0) < 0])
    total_profit = sum(t.get('profit', 0) for t in trades_history)
    
    return jsonify({
        'total_trades': len(trades_history),
        'winning_trades': winning,
        'losing_trades': losing,
        'win_rate': (winning / len(trades_history) * 100) if trades_history else 0,
        'total_profit': total_profit
    })


@app.route('/api/settings', methods=['POST'])
def update_settings():
    """Update dashboard settings"""
    data = request.json
    
    # Update settings (you can add more settings as needed)
    bot_status.update(data)
    
    return jsonify({'success': True, 'settings': bot_status})


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal error: {error}")
    return jsonify({'error': 'Internal server error'}), 500


def main():
    """Start dashboard"""
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*78 + "║")
    print("║" + "📊 BingX Trading Dashboard Starting".center(78) + "║")
    print("║" + " "*78 + "║")
    print("╚" + "="*78 + "╝\n")
    
    # Start data collector
    collector = DashboardDataCollector()
    collector.start()
    
    print("✓ Data collector started")
    print("✓ Dashboard running at http://localhost:5000")
    print("\nPress CTRL+C to stop\n")
    
    try:
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n\nShutting down dashboard...")
        collector.running = False


if __name__ == '__main__':
    main()
