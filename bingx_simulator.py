"""
BingX Real-Time Trading Simulator
Advanced simulator with real BingX market data
"""

import ccxt
import json
from datetime import datetime, timedelta
import logging
import time
from typing import Dict, List, Tuple

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bingx_simulator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class BingXRealTimeSimulator:
    """
    Real-time trading simulator using BingX live market data
    """
    
    def __init__(self, symbol='BTC/USDT', initial_balance=10000, demo=True):
        """
        Initialize simulator
        symbol: Trading pair (e.g., BTC/USDT)
        initial_balance: Starting balance in USDT
        demo: True for no actual trades, False for live trading
        """
        self.symbol = symbol
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.demo = demo
        
        # Initialize BingX
        self.exchange = ccxt.bingx({
            'enableRateLimit': True,
            'timeout': 30000,
        })
        
        # Trading state
        self.position = None
        self.trades = []
        self.prices_history = []
        self.signals = []
        
        logger.info(f"BingX Simulator initialized: {symbol}")
    
    def fetch_live_price(self) -> Dict:
        """Fetch live price data from BingX"""
        try:
            ticker = self.exchange.fetch_ticker(self.symbol)
            return {
                'price': ticker['last'],
                'bid': ticker['bid'],
                'ask': ticker['ask'],
                'high_24h': ticker.get('high', 0),
                'low_24h': ticker.get('low', 0),
                'volume': ticker.get('quoteVolume', 0),
                'timestamp': datetime.now()
            }
        except Exception as e:
            logger.error(f"Failed to fetch price: {e}")
            return None
    
    def calculate_sma_signal(self, prices: List[float], short_period=10, long_period=20) -> str:
        """Calculate SMA trading signal"""
        if len(prices) < long_period:
            return "HOLD"
        
        short_sma = sum(prices[-short_period:]) / short_period
        long_sma = sum(prices[-long_period:]) / long_period
        
        if short_sma > long_sma * 1.001:  # Add 0.1% threshold to avoid noise
            return "BUY"
        elif short_sma < long_sma * 0.999:
            return "SELL"
        return "HOLD"
    
    def calculate_rsi_signal(self, prices: List[float], period=14, overbought=70, oversold=30) -> str:
        """Calculate RSI trading signal"""
        if len(prices) < period:
            return "HOLD"
        
        deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
        gains = [d if d > 0 else 0 for d in deltas[-period:]]
        losses = [abs(d) if d < 0 else 0 for d in deltas[-period:]]
        
        avg_gain = sum(gains) / period
        avg_loss = sum(losses) / period
        
        if avg_loss == 0:
            rsi = 100 if avg_gain > 0 else 0
        else:
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))
        
        if rsi < oversold:
            return "BUY"
        elif rsi > overbought:
            return "SELL"
        return "HOLD"
    
    def calculate_bollinger_signal(self, prices: List[float], period=20, num_std=2) -> str:
        """Calculate Bollinger Bands signal"""
        if len(prices) < period:
            return "HOLD"
        
        recent_prices = prices[-period:]
        sma = sum(recent_prices) / len(recent_prices)
        variance = sum((x - sma) ** 2 for x in recent_prices) / len(recent_prices)
        std = variance ** 0.5
        
        upper_band = sma + (num_std * std)
        lower_band = sma - (num_std * std)
        
        current_price = recent_prices[-1]
        
        if current_price < lower_band:
            return "BUY"
        elif current_price > upper_band:
            return "SELL"
        return "HOLD"
    
    def execute_strategy(self, strategy='sma', current_price: float):
        """Execute trading strategy"""
        signal = "HOLD"
        
        if strategy == 'sma':
            signal = self.calculate_sma_signal(self.prices_history)
        elif strategy == 'rsi':
            signal = self.calculate_rsi_signal(self.prices_history)
        elif strategy == 'bollinger':
            signal = self.calculate_bollinger_signal(self.prices_history)
        
        self.signals.append({
            'timestamp': datetime.now(),
            'price': current_price,
            'signal': signal
        })
        
        # Execute trade
        if signal == "BUY" and self.position is None:
            amount = self.current_balance / current_price * 0.95
            self.position = {
                'amount': amount,
                'entry_price': current_price,
                'entry_time': datetime.now()
            }
            self.current_balance = 0
            
            logger.info(f"BUY: {amount:.4f} @ {current_price:.2f}")
            print(f"  🔴 BUY Signal  | Entry: {current_price:.2f} | Amount: {amount:.4f}")
            
        elif signal == "SELL" and self.position is not None:
            sell_value = self.position['amount'] * current_price
            profit = sell_value - (self.position['amount'] * self.position['entry_price'])
            profit_percent = (profit / (self.position['amount'] * self.position['entry_price'])) * 100
            
            trade = {
                'type': 'SELL',
                'entry_price': self.position['entry_price'],
                'exit_price': current_price,
                'amount': self.position['amount'],
                'profit': profit,
                'profit_percent': profit_percent,
                'duration_minutes': (datetime.now() - self.position['entry_time']).total_seconds() / 60
            }
            
            self.trades.append(trade)
            self.current_balance = sell_value
            self.position = None
            
            logger.info(f"SELL: Profit: {profit:.2f} ({profit_percent:.2f}%)")
            print(f"  🟢 SELL Signal | Exit: {current_price:.2f} | Profit: {profit:.2f} USDT ({profit_percent:.2f}%)")
        
        return signal
    
    def run_live_simulation(self, duration_minutes=60, interval_seconds=60, strategy='sma'):
        """Run live simulation with real market data"""
        print(f"\n{'='*80}")
        print(f"🚀 BingX REAL-TIME SIMULATOR")
        print(f"{'='*80}")
        print(f"Symbol:              {self.symbol}")
        print(f"Strategy:            {strategy.upper()}")
        print(f"Initial Balance:     {self.initial_balance:.2f} USDT")
        print(f"Duration:            {duration_minutes} minutes")
        print(f"Update Interval:     Every {interval_seconds} seconds")
        print(f"{'='*80}\n")
        
        start_time = datetime.now()
        update_count = 0
        
        try:
            while (datetime.now() - start_time).total_seconds() < (duration_minutes * 60):
                # Fetch live price
                price_data = self.fetch_live_price()
                
                if not price_data:
                    time.sleep(interval_seconds)
                    continue
                
                current_price = price_data['price']
                self.prices_history.append(current_price)
                update_count += 1
                
                # Print current status
                elapsed = (datetime.now() - start_time).total_seconds() / 60
                status = "📊"
                
                if self.position:
                    unrealized_pnl = (current_price - self.position['entry_price']) * self.position['amount']
                    unrealized_pnl_percent = (unrealized_pnl / (self.position['entry_price'] * self.position['amount'])) * 100
                    print(f"[{elapsed:5.1f}min] {status} Price: ${current_price:12.2f} | "
                          f"Position: {self.position['amount']:.4f} | "
                          f"U.PnL: {unrealized_pnl:+8.2f} ({unrealized_pnl_percent:+6.2f}%)")
                else:
                    print(f"[{elapsed:5.1f}min] {status} Price: ${current_price:12.2f} | "
                          f"Balance: {self.current_balance:12.2f} USDT | "
                          f"Trades: {len(self.trades)}")
                
                # Execute strategy
                if len(self.prices_history) >= 20:
                    self.execute_strategy(strategy, current_price)
                
                time.sleep(interval_seconds)
        
        except KeyboardInterrupt:
            print("\n\nSimulation interrupted by user")
        
        # Close open position
        if self.position:
            final_price = self.prices_history[-1]
            sell_value = self.position['amount'] * final_price
            profit = sell_value - (self.position['amount'] * self.position['entry_price'])
            profit_percent = (profit / (self.position['amount'] * self.position['entry_price'])) * 100
            
            trade = {
                'type': 'CLOSE',
                'entry_price': self.position['entry_price'],
                'exit_price': final_price,
                'amount': self.position['amount'],
                'profit': profit,
                'profit_percent': profit_percent,
                'closed_at_end': True
            }
            
            self.trades.append(trade)
            self.current_balance = sell_value
            self.position = None
        
        # Calculate results
        results = self._calculate_results(update_count)
        self._print_results(results)
        
        return results
    
    def _calculate_results(self, updates) -> Dict:
        """Calculate simulation results"""
        total_trades = len(self.trades)
        winning_trades = len([t for t in self.trades if t['profit'] > 0])
        losing_trades = len([t for t in self.trades if t['profit'] < 0])
        total_profit = sum(t['profit'] for t in self.trades)
        
        return {
            'symbol': self.symbol,
            'initial_balance': self.initial_balance,
            'final_balance': self.current_balance,
            'total_profit': total_profit,
            'profit_percent': (total_profit / self.initial_balance) * 100 if self.initial_balance > 0 else 0,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': (winning_trades / total_trades * 100) if total_trades > 0 else 0,
            'prices_monitored': len(self.prices_history),
            'price_range': f"${min(self.prices_history):.2f} - ${max(self.prices_history):.2f}" if self.prices_history else "N/A",
            'trades': self.trades,
            'timestamp': datetime.now().isoformat()
        }
    
    def _print_results(self, results: Dict):
        """Print simulation results"""
        print(f"\n{'='*80}")
        print(f"📊 SIMULATION RESULTS")
        print(f"{'='*80}")
        print(f"Symbol:              {results['symbol']}")
        print(f"Initial Balance:     ${results['initial_balance']:,.2f}")
        print(f"Final Balance:       ${results['final_balance']:,.2f}")
        print(f"Total Profit/Loss:   ${results['total_profit']:+,.2f} ({results['profit_percent']:+.2f}%)")
        print(f"{'─'*80}")
        print(f"Total Trades:        {results['total_trades']}")
        print(f"Winning Trades:      {results['winning_trades']}")
        print(f"Losing Trades:       {results['losing_trades']}")
        print(f"Win Rate:            {results['win_rate']:.2f}%")
        print(f"{'─'*80}")
        print(f"Price Range:         {results['price_range']}")
        print(f"Data Points:         {results['prices_monitored']}")
        print(f"{'='*80}\n")
        
        if results['trades']:
            print("📈 TRADE DETAILS:")
            print(f"{'─'*80}")
            for idx, trade in enumerate(results['trades'], 1):
                print(f"\nTrade #{idx}:")
                print(f"  Entry: ${trade['entry_price']:.2f} | Exit: ${trade['exit_price']:.2f} | "
                      f"Profit: ${trade['profit']:+.2f} ({trade['profit_percent']:+.2f}%)")
            print(f"{'─'*80}\n")


def main():
    """Main execution"""
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*78 + "║")
    print("║" + "🎯 BingX REAL-TIME TRADING SIMULATOR".center(78) + "║")
    print("║" + " "*78 + "║")
    print("╚" + "="*78 + "╝\n")
    
    # Get user input
    symbol = input("Enter trading pair (e.g., BTC/USDT): ").strip().upper() or "BTC/USDT"
    balance = float(input("Enter initial balance (USDT): ").strip() or "10000")
    
    print("\nSelect Strategy:")
    print("1. SMA (Simple Moving Average)")
    print("2. RSI (Relative Strength Index)")
    print("3. Bollinger Bands")
    
    strategy_choice = input("\nEnter choice (1-3): ").strip()
    strategy_map = {"1": "sma", "2": "rsi", "3": "bollinger"}
    strategy = strategy_map.get(strategy_choice, "sma")
    
    duration = int(input("Duration in minutes (1-120): ").strip() or "30")
    interval = int(input("Update interval in seconds (5-300): ").strip() or "30")
    
    # Run simulator
    simulator = BingXRealTimeSimulator(symbol=symbol, initial_balance=balance, demo=True)
    results = simulator.run_live_simulation(duration_minutes=duration, interval_seconds=interval, strategy=strategy)
    
    # Save results
    filename = f"bingx_sim_{symbol.replace('/', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    try:
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        print(f"✓ Results saved to {filename}")
    except Exception as e:
        logger.error(f"Failed to save results: {e}")
        print(f"✗ Failed to save results: {e}")


if __name__ == "__main__":
    main()
