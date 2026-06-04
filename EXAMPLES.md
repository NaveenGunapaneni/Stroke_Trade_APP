# Advanced Examples & Extensions

## Example 1: Custom Strategy with Additional Filters

```python
# custom_strategy.py
from strategy import SignalGenerator
import pandas as pd

class AdvancedStrategy(SignalGenerator):
    """Extended strategy with additional filters."""
    
    def _evaluate_entry_conditions(self, df, latest, confluence):
        """Add custom entry logic."""
        
        # Get base signal
        signal = super()._evaluate_entry_conditions(df, latest, confluence)
        if signal is None:
            return None
        
        direction, entry_price, structure = signal
        
        # Additional filter: Check RSI extremes
        rsi = latest.get("rsi")
        if rsi is not None:
            if direction == "BUY" and rsi > 70:
                # Overbought - skip
                return None
            elif direction == "SELL" and rsi < 30:
                # Oversold - skip
                return None
        
        # Additional filter: Check MACD histogram
        macd_hist = latest.get("macd_hist")
        if macd_hist is not None:
            if direction == "BUY" and macd_hist < 0:
                # MACD not bullish - skip
                return None
            elif direction == "SELL" and macd_hist > 0:
                # MACD not bearish - skip
                return None
        
        return signal

# Usage
from trading_system import TradingSystem
from config import STRATEGY_CONFIG, RISK_CONFIG, EXECUTION_CONFIG

system = TradingSystem()
system.signal_generator = AdvancedStrategy(STRATEGY_CONFIG)
system.run_once()
```

---

## Example 2: Telegram Notifications

```python
# notifications/telegram_notifier.py
from notifications.notifier import Notifier
from strategy.signal_generator import TradeSignal
import os
from telegram import Bot
from telegram.error import TelegramError

class TelegramNotifier(Notifier):
    """Send signals via Telegram."""
    
    def __init__(self, token: str, chat_id: str):
        """
        Initialize Telegram notifier.
        
        Args:
            token: Telegram bot token
            chat_id: Chat ID to send messages to
        """
        self.bot = Bot(token=token)
        self.chat_id = chat_id
    
    def send_signal(self, signal: TradeSignal) -> bool:
        """Send signal via Telegram."""
        try:
            message = f"""
🚨 TRADE SIGNAL ALERT

Direction: {signal.direction}
Entry: {signal.entry_price:.2f}
SL: {signal.stop_loss:.2f}
TP: {signal.take_profit:.2f}
Size: {signal.position_size:.2f}
Confidence: {signal.confluence_score:.1%}

Trend: {signal.current_trend}
Structure: {signal.structure_level}
Momentum: {signal.momentum_signal}

Reasoning: {signal.reasoning}
"""
            self.bot.send_message(chat_id=self.chat_id, text=message)
            return True
        except TelegramError as e:
            print(f"Telegram error: {e}")
            return False
    
    def send_message(self, message: str) -> bool:
        """Send generic message."""
        try:
            self.bot.send_message(chat_id=self.chat_id, text=message)
            return True
        except TelegramError:
            return False
    
    def get_user_response(self, timeout_seconds: int = 300) -> str:
        """
        Wait for user response via Telegram.
        (Simplified - in production, use inline keyboards)
        """
        # For now, fall back to CLI
        from notifications.cli_notifier import CLINotifier
        cli = CLINotifier()
        return cli.get_user_response(timeout_seconds)

# Usage
from config import NOTIFICATION_CONFIG

notifier = TelegramNotifier(
    token=os.getenv("TELEGRAM_TOKEN"),
    chat_id=os.getenv("TELEGRAM_CHAT_ID"),
)

system.notifier = notifier
system.run_once()
```

---

## Example 3: MetaTrader5 Integration

```python
# execution/mt5_broker.py
import MetaTrader5 as mt5
from execution.order_manager import Order, OrderStatus

class MT5Broker:
    """Real MetaTrader5 broker integration."""
    
    def __init__(self, account: int, password: str, server: str):
        """
        Initialize MT5 connection.
        
        Args:
            account: MT5 account number
            password: MT5 password
            server: MT5 server name
        """
        if not mt5.initialize():
            raise Exception("MT5 initialization failed")
        
        if not mt5.login(account, password, server):
            raise Exception("MT5 login failed")
        
        self.account = account
        self.order_manager = OrderManager()
    
    def place_order(
        self,
        symbol: str,
        direction: str,
        entry_price: float,
        stop_loss: float,
        take_profit: float,
        position_size: float,
    ) -> Order:
        """Place order on MT5."""
        
        # Prepare order
        order_type = mt5.ORDER_TYPE_BUY if direction == "BUY" else mt5.ORDER_TYPE_SELL
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": position_size,
            "type": order_type,
            "price": entry_price,
            "sl": stop_loss,
            "tp": take_profit,
            "deviation": 20,
            "magic": 234000,
            "comment": "Trading System",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        # Send order
        result = mt5.order_send(request)
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            raise Exception(f"Order failed: {result.comment}")
        
        # Create order object
        order = self.order_manager.create_order(
            symbol=symbol,
            direction=direction,
            entry_price=entry_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            position_size=position_size,
        )
        
        order.order_id = str(result.order)
        order.status = OrderStatus.OPEN
        
        return order
    
    def close_order(
        self,
        order_id: str,
        exit_price: float,
        exit_reason: str = "MANUAL",
    ) -> bool:
        """Close order on MT5."""
        
        order = self.order_manager.get_order_by_id(order_id)
        if not order:
            return False
        
        # Prepare close request
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": order.symbol,
            "volume": order.position_size,
            "type": mt5.ORDER_TYPE_SELL if order.direction == "BUY" else mt5.ORDER_TYPE_BUY,
            "position": int(order_id),
            "price": exit_price,
            "deviation": 20,
            "magic": 234000,
            "comment": f"Close: {exit_reason}",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        # Send close request
        result = mt5.order_send(request)
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            return False
        
        # Update order
        self.order_manager.close_order(order_id, exit_price, exit_reason)
        return True
    
    def get_balance(self) -> float:
        """Get account balance from MT5."""
        account_info = mt5.account_info()
        return account_info.balance if account_info else 0.0

# Usage
broker = MT5Broker(
    account=123456,
    password="password",
    server="MetaQuotes-Demo",
)

system.broker = broker
system.run_once()
```

---

## Example 4: Higher Timeframe Confirmation

```python
# strategy/multi_timeframe_strategy.py
from data import fetch_multiple_timeframes, resample_data
from indicators import add_all_indicators, add_structure_levels
import pandas as pd

class MultiTimeframeStrategy:
    """Strategy with higher timeframe confirmation."""
    
    def __init__(self, config):
        self.config = config
        self.signal_generator = SignalGenerator(config)
    
    def generate_signal_with_confirmation(
        self,
        df_15m: pd.DataFrame,
        df_1h: pd.DataFrame,
        df_4h: pd.DataFrame,
    ):
        """
        Generate signal only if confirmed on higher timeframes.
        
        Args:
            df_15m: 15-minute data
            df_1h: 1-hour data
            df_4h: 4-hour data
        
        Returns:
            TradeSignal or None
        """
        
        # Generate signal on 15m
        signal_15m = self.signal_generator.generate_signal(df_15m, 1.0)
        if signal_15m is None:
            return None
        
        # Check 1h confirmation
        signal_1h = self.signal_generator.generate_signal(df_1h, 1.0)
        if signal_1h is None or signal_1h.direction != signal_15m.direction:
            return None  # No confirmation
        
        # Check 4h confirmation
        signal_4h = self.signal_generator.generate_signal(df_4h, 1.0)
        if signal_4h is None or signal_4h.direction != signal_15m.direction:
            return None  # No confirmation
        
        # All timeframes aligned - strong signal
        signal_15m.reasoning += " | ✓ Confirmed on 1H and 4H"
        signal_15m.confluence_score = min(1.0, signal_15m.confluence_score + 0.2)
        
        return signal_15m

# Usage
from data import fetch_multiple_timeframes

data = fetch_multiple_timeframes(
    symbol="GC=F",
    timeframes=["15m", "1h", "4h"],
    period="7d",
)

strategy = MultiTimeframeStrategy(config)
signal = strategy.generate_signal_with_confirmation(
    df_15m=data["15m"],
    df_1h=data["1h"],
    df_4h=data["4h"],
)
```

---

## Example 5: Session Filters

```python
# strategy/session_filter.py
from datetime import datetime, time

class SessionFilter:
    """Filter trades by trading session."""
    
    # Define sessions (UTC times)
    SESSIONS = {
        "tokyo": {"start": time(0, 0), "end": time(9, 0)},
        "london": {"start": time(8, 0), "end": time(17, 0)},
        "newyork": {"start": time(13, 0), "end": time(22, 0)},
    }
    
    @staticmethod
    def get_current_session() -> str:
        """Get current trading session."""
        now = datetime.utcnow().time()
        
        for session, times in SessionFilter.SESSIONS.items():
            if times["start"] <= now < times["end"]:
                return session
        
        return "closed"
    
    @staticmethod
    def is_session_active(session: str) -> bool:
        """Check if session is active."""
        return SessionFilter.get_current_session() == session
    
    @staticmethod
    def can_trade_in_session(session: str, allowed_sessions: list) -> bool:
        """Check if trading is allowed in current session."""
        return SessionFilter.get_current_session() in allowed_sessions

# Usage
from strategy.session_filter import SessionFilter

# Only trade during London and New York sessions
allowed_sessions = ["london", "newyork"]

if SessionFilter.can_trade_in_session("", allowed_sessions):
    system.run_once()
else:
    print(f"Trading not allowed in {SessionFilter.get_current_session()} session")
```

---

## Example 6: Performance Analysis

```python
# analysis/performance_analyzer.py
import pandas as pd
from pathlib import Path

class PerformanceAnalyzer:
    """Analyze trading performance."""
    
    def __init__(self, trades_csv: str):
        """Load trades from CSV."""
        self.df = pd.read_csv(trades_csv)
        self.df["entry_time"] = pd.to_datetime(self.df["entry_time"])
        self.df["exit_time"] = pd.to_datetime(self.df["exit_time"])
    
    def get_daily_pnl(self) -> pd.Series:
        """Get PnL by day."""
        self.df["date"] = self.df["exit_time"].dt.date
        return self.df.groupby("date")["pnl"].sum()
    
    def get_hourly_pnl(self) -> pd.Series:
        """Get PnL by hour of day."""
        self.df["hour"] = self.df["exit_time"].dt.hour
        return self.df.groupby("hour")["pnl"].sum()
    
    def get_direction_stats(self) -> dict:
        """Get stats by direction."""
        stats = {}
        for direction in ["BUY", "SELL"]:
            trades = self.df[self.df["direction"] == direction]
            stats[direction] = {
                "count": len(trades),
                "win_rate": (trades["pnl"] > 0).sum() / len(trades) * 100,
                "avg_pnl": trades["pnl"].mean(),
                "total_pnl": trades["pnl"].sum(),
            }
        return stats
    
    def get_consecutive_losses(self) -> int:
        """Get current consecutive losses."""
        losses = (self.df["pnl"] < 0).values
        count = 0
        for loss in reversed(losses):
            if loss:
                count += 1
            else:
                break
        return count
    
    def print_report(self) -> None:
        """Print performance report."""
        print("\n" + "="*60)
        print("PERFORMANCE ANALYSIS")
        print("="*60)
        
        print("\nDaily PnL:")
        print(self.get_daily_pnl())
        
        print("\nDirection Stats:")
        for direction, stats in self.get_direction_stats().items():
            print(f"\n{direction}:")
            print(f"  Count: {stats['count']}")
            print(f"  Win Rate: {stats['win_rate']:.1f}%")
            print(f"  Avg PnL: ${stats['avg_pnl']:.2f}")
            print(f"  Total PnL: ${stats['total_pnl']:.2f}")
        
        print(f"\nConsecutive Losses: {self.get_consecutive_losses()}")
        print("="*60 + "\n")

# Usage
analyzer = PerformanceAnalyzer("logs/trades.csv")
analyzer.print_report()
```

---

## Example 7: Parameter Optimization

```python
# optimization/parameter_optimizer.py
from backtesting import BacktestEngine
from config import STRATEGY_CONFIG, RISK_CONFIG, EXECUTION_CONFIG
from data import fetch_gold_data
from dataclasses import replace

class ParameterOptimizer:
    """Optimize strategy parameters."""
    
    def __init__(self, config):
        self.config = config
    
    def optimize_ema_periods(
        self,
        df,
        fast_range: range,
        slow_range: range,
    ) -> dict:
        """
        Optimize EMA periods.
        
        Args:
            df: Historical data
            fast_range: Range for fast EMA (e.g., range(10, 30))
            slow_range: Range for slow EMA (e.g., range(40, 100))
        
        Returns:
            Best parameters and results
        """
        best_result = None
        best_params = None
        
        for fast in fast_range:
            for slow in slow_range:
                if fast >= slow:
                    continue
                
                # Create config with new parameters
                config = replace(
                    self.config.strategy,
                    ema_fast=fast,
                    ema_slow=slow,
                )
                
                # Run backtest
                engine = BacktestEngine(self.config)
                engine.signal_generator.config = config
                results = engine.run(df, auto_approve=True)
                
                # Track best
                if best_result is None or results.get("profit_factor", 0) > best_result.get("profit_factor", 0):
                    best_result = results
                    best_params = {"ema_fast": fast, "ema_slow": slow}
        
        return {
            "best_params": best_params,
            "best_result": best_result,
        }

# Usage
optimizer = ParameterOptimizer(config)

df = fetch_gold_data(
    symbol="GC=F",
    interval="15m",
    start_date="2024-01-01",
    end_date="2025-01-01",
)

results = optimizer.optimize_ema_periods(
    df=df,
    fast_range=range(10, 30, 5),
    slow_range=range(40, 100, 10),
)

print(f"Best EMA periods: {results['best_params']}")
print(f"Profit Factor: {results['best_result']['profit_factor']:.2f}")
```

---

## Example 8: Risk Scenario Testing

```python
# risk/scenario_tester.py

class RiskScenarioTester:
    """Test risk management under different scenarios."""
    
    @staticmethod
    def test_max_drawdown_scenario(
        risk_manager,
        trades_pnl: list,
    ) -> bool:
        """
        Test if system stops trading at max drawdown.
        
        Args:
            risk_manager: RiskManager instance
            trades_pnl: List of trade PnLs
        
        Returns:
            True if system correctly stops trading
        """
        initial_balance = 10000
        balance = initial_balance
        
        for pnl in trades_pnl:
            balance += pnl
            risk_manager.update_balance(balance)
            
            metrics = risk_manager.get_risk_metrics()
            
            if metrics.current_drawdown_percent > risk_manager.config.max_drawdown_percent:
                return metrics.can_trade == False
        
        return True
    
    @staticmethod
    def test_max_trades_per_day(
        risk_manager,
        num_trades: int,
    ) -> bool:
        """Test if system limits trades per day."""
        from datetime import datetime
        from risk import Trade
        
        for i in range(num_trades + 1):
            trade = Trade(
                entry_time=datetime.now(),
                exit_time=datetime.now(),
                direction="BUY",
                entry_price=2050,
                exit_price=2055,
                position_size=0.5,
                pnl=250,
                pnl_percent=0.5,
            )
            risk_manager.add_trade(trade)
        
        metrics = risk_manager.get_risk_metrics()
        return metrics.trades_today > risk_manager.config.max_trades_per_day

# Usage
from risk import RiskManager

tester = RiskScenarioTester()
manager = RiskManager(RISK_CONFIG)

# Test max drawdown
trades_pnl = [-500, -300, -200, -100]  # Losing streak
assert tester.test_max_drawdown_scenario(manager, trades_pnl)

print("✓ Risk management tests passed")
```

---

These examples show how to extend the system for production use. Start with the basic system, then add these features as needed.
