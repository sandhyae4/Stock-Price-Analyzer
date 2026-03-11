from collections import deque
import time

import utils.transport
import utils.session
class StockAnalyzer:
    def __init__(self):
        self.prices = []
        self.stream_prices = []
        
    def add_prices(self, prices):
        """Add stock prices"""
        self.prices = prices
        
    def next_greater_price(self):
        """Find next greater price for each day using stack"""
        if not self.prices:
            return []
        
        result = [-1] * len(self.prices)
        stack = []
        
        for i in range(len(self.prices)):
            while stack and self.prices[i] > self.prices[stack[-1]]:
                idx = stack.pop()
                result[idx] = self.prices[i]
            stack.append(i)
        
        return result
    
    def max_profit_single(self):
        """Maximum profit with single buy-sell transaction"""
        if not self.prices or len(self.prices) < 2:
            return 0, -1, -1
        
        min_price = self.prices[0]
        max_profit = 0
        buy_day = 0
        sell_day = 0
        temp_buy = 0
        
        for i in range(1, len(self.prices)):
            if self.prices[i] < min_price:
                min_price = self.prices[i]
                temp_buy = i
            
            profit = self.prices[i] - min_price
            if profit > max_profit:
                max_profit = profit
                buy_day = temp_buy
                sell_day = i
        
        return max_profit, buy_day, sell_day
    
    def max_profit_multiple(self):
        """Maximum profit with multiple buy-sell transactions"""
        if not self.prices or len(self.prices) < 2:
            return 0, []
        
        total_profit = 0
        transactions = []
        i = 0
        
        while i < len(self.prices) - 1:
            # Find local minimum (buy)
            while i < len(self.prices) - 1 and self.prices[i] >= self.prices[i + 1]:
                i += 1
            
            if i == len(self.prices) - 1:
                break
            
            buy = i
            i += 1
            
            # Find local maximum (sell)
            while i < len(self.prices) and self.prices[i] >= self.prices[i - 1]:
                i += 1
            
            sell = i - 1
            profit = self.prices[sell] - self.prices[buy]
            total_profit += profit
            transactions.append((buy, sell, profit))
        
        return total_profit, transactions
    
    def simple_moving_average(self, window):
        """Calculate Simple Moving Average (SMA)"""
        if not self.prices or window > len(self.prices):
            return []
        
        sma = []
        for i in range(len(self.prices)):
            if i < window - 1:
                sma.append(None)
            else:
                avg = sum(self.prices[i - window + 1:i + 1]) / window
                sma.append(round(avg, 2))
        
        return sma
    
    def exponential_moving_average(self, window):
        """Calculate Exponential Moving Average (EMA)"""
        if not self.prices or window > len(self.prices):
            return []
        
        ema = []
        multiplier = 2 / (window + 1)
        
        # First EMA is SMA
        sma = sum(self.prices[:window]) / window
        ema.append(round(sma, 2))
        
        # Calculate EMA for remaining prices
        for i in range(window, len(self.prices)):
            ema_value = (self.prices[i] - ema[-1]) * multiplier + ema[-1]
            ema.append(round(ema_value, 2))
        
        # Pad with None for first window-1 values
        return [None] * (window - 1) + ema
    
    def stream_add(self, price):
        """Add price to stream"""
        self.stream_prices.append(price)
        
    def stream_sma(self, window):
        """Get current SMA from stream"""
        if len(self.stream_prices) < window:
            return None
        
        return round(sum(self.stream_prices[-window:]) / window, 2)
    
    def stream_max_profit(self):
        """Get current max profit from stream"""
        if len(self.stream_prices) < 2:
            return 0
        
        min_price = self.stream_prices[0]
        max_profit = 0
        
        for price in self.stream_prices[1:]:
            max_profit = max(max_profit, price - min_price)
            min_price = min(min_price, price)
        
        return max_profit
    
    def stream_reset(self):
        """Reset stream"""
        self.stream_prices = []

def main():
    print("=== Stock Price Analyzer ===\n")
    
    analyzer = StockAnalyzer()
    
    print("Commands:")
    print("  load <prices>           - Load prices (e.g., load 100,80,60,70,60,75,85)")
    print("  nextgreater             - Find next greater price for each day")
    print("  maxprofit               - Max profit (single transaction)")
    print("  maxprofit-multi         - Max profit (multiple transactions)")
    print("  sma <window>            - Simple Moving Average")
    print("  ema <window>            - Exponential Moving Average")
    print("  stream <price>          - Add price to stream")
    print("  stream-sma <window>     - Current SMA from stream")
    print("  stream-profit           - Current max profit from stream")
    print("  stream-reset            - Reset stream")
    print("  stream-auto             - Auto stream simulation")
    print("  help                    - Show examples")
    print("  exit                    - Quit\n")
    
    while True:
        try:
            cmd = input("stock> ").strip()
            
            if not cmd:
                continue
            
            parts = cmd.split()
            command = parts[0]
            
            if command == 'exit':
                break
            
            elif command == 'load' and len(parts) >= 2:
                prices_str = parts[1]
                prices = [float(p) for p in prices_str.split(',')]
                analyzer.add_prices(prices)
                print(f"Loaded {len(prices)} prices: {prices}\n")
            
            elif command == 'nextgreater':
                if not analyzer.prices:
                    print("No prices loaded. Use 'load' command first.\n")
                else:
                    result = analyzer.next_greater_price()
                    print("Next Greater Price:")
                    for i, (price, next_price) in enumerate(zip(analyzer.prices, result)):
                        next_str = str(next_price) if next_price != -1 else "None"
                        print(f"  Day {i}: Price={price} -> Next Greater={next_str}")
                    print()
            
            elif command == 'maxprofit':
                if not analyzer.prices:
                    print("No prices loaded. Use 'load' command first.\n")
                else:
                    profit, buy, sell = analyzer.max_profit_single()
                    if profit > 0:
                        print(f"Max Profit: {profit}")
                        print(f"Buy Day: {buy} (Price={analyzer.prices[buy]})")
                        print(f"Sell Day: {sell} (Price={analyzer.prices[sell]})\n")
                    else:
                        print("No profit possible\n")
            
            elif command == 'maxprofit-multi':
                if not analyzer.prices:
                    print("No prices loaded. Use 'load' command first.\n")
                else:
                    total, transactions = analyzer.max_profit_multiple()
                    print(f"Total Profit: {total}")
                    print(f"Transactions: {len(transactions)}")
                    for i, (buy, sell, profit) in enumerate(transactions, 1):
                        print(f"  {i}. Buy Day {buy} (${analyzer.prices[buy]}) -> Sell Day {sell} (${analyzer.prices[sell]}) = Profit ${profit}")
                    print()
            
            elif command == 'sma' and len(parts) >= 2:
                if not analyzer.prices:
                    print("No prices loaded. Use 'load' command first.\n")
                else:
                    window = int(parts[1])
                    sma = analyzer.simple_moving_average(window)
                    print(f"Simple Moving Average (window={window}):")
                    for i, (price, avg) in enumerate(zip(analyzer.prices, sma)):
                        avg_str = str(avg) if avg is not None else "N/A"
                        print(f"  Day {i}: Price={price}, SMA={avg_str}")
                    print()
            
            elif command == 'ema' and len(parts) >= 2:
                if not analyzer.prices:
                    print("No prices loaded. Use 'load' command first.\n")
                else:
                    window = int(parts[1])
                    ema = analyzer.exponential_moving_average(window)
                    print(f"Exponential Moving Average (window={window}):")
                    for i, (price, avg) in enumerate(zip(analyzer.prices, ema)):
                        avg_str = str(avg) if avg is not None else "N/A"
                        print(f"  Day {i}: Price={price}, EMA={avg_str}")
                    print()
            
            elif command == 'stream' and len(parts) >= 2:
                price = float(parts[1])
                analyzer.stream_add(price)
                print(f"Added price: {price} (Total: {len(analyzer.stream_prices)} prices)\n")
            
            elif command == 'stream-sma' and len(parts) >= 2:
                window = int(parts[1])
                sma = analyzer.stream_sma(window)
                if sma:
                    print(f"Current SMA({window}): {sma}\n")
                else:
                    print(f"Not enough data. Need {window} prices.\n")
            
            elif command == 'stream-profit':
                profit = analyzer.stream_max_profit()
                print(f"Current Max Profit: {profit}\n")
            
            elif command == 'stream-reset':
                analyzer.stream_reset()
                print("Stream reset\n")
            
            elif command == 'stream-auto':
                print("Auto streaming simulation (10 prices)...\n")
                test_prices = [100, 95, 102, 98, 105, 110, 108, 115, 112, 120]
                analyzer.stream_reset()
                
                for i, price in enumerate(test_prices):
                    analyzer.stream_add(price)
                    sma3 = analyzer.stream_sma(3)
                    profit = analyzer.stream_max_profit()
                    sma_str = str(sma3) if sma3 else "N/A"
                    print(f"Day {i}: Price={price}, SMA(3)={sma_str}, MaxProfit={profit}")
                    time.sleep(0.3)
                print()
            
            elif command == 'help':
                print("Examples:")
                print("  load 100,80,60,70,60,75,85")
                print("  nextgreater")
                print("  maxprofit")
                print("  maxprofit-multi")
                print("  sma 3")
                print("  ema 3")
                print("  stream 100")
                print("  stream 95")
                print("  stream-sma 3")
                print("  stream-profit")
                print("  stream-auto\n")
            
            else:
                print("Invalid command. Type 'help' for examples.\n")
                
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}\n")

if __name__ == '__main__':
    main()
