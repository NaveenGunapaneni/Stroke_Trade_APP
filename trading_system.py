"""
Main trading system orchestrator.
Coordinates all modules: data, strategy, risk, execution, notifications.
"""

import pandas as pd
from datetime import datetime
from typing import Optional

from config import (
    STRATEGY_CONFIG,
    RISK_CONFIG,
    RISK_GUARD_CONFIG,
    EXECUTION_CONFIG,
    NOTIFICATION_CONFIG,
)
from data import fetch_gold_data
from indicators import add_all_indicators, add_structure_levels
from strategy import SignalGenerator
from risk import PositionSizer, RiskManager
from execution import PaperBroker
from notifications import CLINotifier
from trade_logging import TradeLogger
from risk_guard import DecisionEngine


class TradingSystem:
    """Main trading system - orchestrates all components."""
    
    def __init__(
        self,
        strategy_config=None,
        risk_config=None,
        risk_guard_config=None,
        execution_config=None,
        notification_config=None,
    ):
        """
        Initialize trading system.
        
        Args:
            strategy_config: StrategyConfig object
            risk_config: RiskConfig object
            execution_config: ExecutionConfig object
            notification_config: NotificationConfig object
        """
        self.strategy_config = strategy_config or STRATEGY_CONFIG
        self.risk_config = risk_config or RISK_CONFIG
        self.risk_guard_config = risk_guard_config or RISK_GUARD_CONFIG
        self.execution_config = execution_config or EXECUTION_CONFIG
        self.notification_config = notification_config or NOTIFICATION_CONFIG
        
        # Initialize components
        self.signal_generator = SignalGenerator(self.strategy_config)
        self.position_sizer = PositionSizer(self.risk_config)
        self.risk_manager = RiskManager(self.risk_config)
        self.broker = PaperBroker(self.execution_config.account_balance)
        self.risk_guard = DecisionEngine(
            self.risk_guard_config,
            self.execution_config.account_balance,
        )
        self.notifier = CLINotifier()
        self.logger = TradeLogger(self.notification_config.log_dir)
        
        # State
        self.current_signal: Optional[object] = None
        self.is_running = False
    
    def fetch_market_data(self, period: str = "7d") -> pd.DataFrame:
        """
        Fetch and prepare market data.
        
        Args:
            period: Period to fetch (e.g., "7d", "1mo")
        
        Returns:
            Prepared dataframe with all indicators
        """
        print(f"📊 Fetching {self.execution_config.symbol} data ({period})...")
        
        df = fetch_gold_data(
            symbol="GC=F",
            interval=self.execution_config.timeframe,
            period=period,
        )
        
        if df.empty:
            print("❌ Failed to fetch data")
            return df
        
        print(f"✓ Fetched {len(df)} bars")
        
        # Add indicators
        df = add_all_indicators(df, self.strategy_config)
        df = add_structure_levels(df, self.strategy_config.lookback_structure)
        
        return df
    
    def generate_signal(self, df: pd.DataFrame) -> Optional[object]:
        """
        Generate trade signal from market data.
        
        Args:
            df: OHLCV dataframe with indicators
        
        Returns:
            TradeSignal object or None
        """
        if df.empty:
            return None
        
        # Check risk constraints
        risk_metrics = self.risk_manager.get_risk_metrics()
        if not risk_metrics.can_trade:
            print(f"⚠️  Cannot trade: {risk_metrics.reason}")
            return None
        
        # Calculate position size
        latest = df.iloc[-1]
        current_price = latest["close"]
        
        # Estimate SL/TP for position sizing
        atr = latest["atr"]
        estimated_sl = current_price - (atr * self.strategy_config.atr_multiplier_sl)
        estimated_tp = current_price + (atr * self.strategy_config.atr_multiplier_tp * 2)
        
        position_size_obj = self.position_sizer.calculate_position_size(
            account_balance=self.broker.get_balance(),
            entry_price=current_price,
            stop_loss=estimated_sl,
            take_profit=estimated_tp,
        )
        
        # Generate signal
        signal = self.signal_generator.generate_signal(
            df=df,
            position_size=position_size_obj.units,
            risk_reward_ratio=2.0,
        )
        if signal is None:
            return None
        
        guard_decision = self.risk_guard.evaluate(
            signal=signal,
            df=df,
            current_balance=self.broker.get_balance(),
            timestamp=signal.timestamp,
        )
        print("\n" + guard_decision.format())
        if not guard_decision.approved:
            self.logger.log_signal(signal, user_action="RISK_GUARD_REJECT")
            return None
        
        return signal
    
    def request_user_approval(self, signal: object) -> str:
        """
        Request user approval for trade signal.
        
        Args:
            signal: TradeSignal object
        
        Returns:
            User response: "APPROVE", "REJECT", "MODIFY", "QUIT"
        """
        self.notifier.send_signal(signal)
        response = self.notifier.get_user_response()
        
        if response == "MODIFY":
            signal = self.notifier.get_modified_signal(signal)
            print("✓ Signal modified")
        
        self.logger.log_signal(signal, user_action=response)
        
        return response
    
    def execute_trade(self, signal: object) -> Optional[str]:
        """
        Execute approved trade signal.
        
        Args:
            signal: TradeSignal object
        
        Returns:
            Order ID or None if failed
        """
        print(f"\n📈 Executing {signal.direction} trade...")
        
        order = self.broker.place_order(
            symbol=self.execution_config.symbol,
            direction=signal.direction,
            entry_price=signal.entry_price,
            stop_loss=signal.stop_loss,
            take_profit=signal.take_profit,
            position_size=signal.position_size,
        )
        
        print(f"✓ Order placed: {order.order_id}")
        print(f"  Entry: {order.entry_price:.2f}")
        print(f"  SL: {order.stop_loss:.2f}")
        print(f"  TP: {order.take_profit:.2f}")
        print(f"  Size: {order.position_size:.2f}")
        
        return order.order_id
    
    def monitor_trade(self, order_id: str, df: pd.DataFrame) -> bool:
        """
        Monitor open trade and close if SL/TP hit.
        
        Args:
            order_id: Order ID
            df: Current market data
        
        Returns:
            True if trade was closed
        """
        if df.empty:
            return False
        
        current_price = df.iloc[-1]["close"]
        
        # Check stop loss
        if self.broker.check_stop_loss(order_id, current_price):
            print(f"🛑 Stop loss hit at {current_price:.2f}")
            self.broker.close_order(order_id, current_price, "SL")
            
            order = self.broker.order_manager.get_order_by_id(order_id)
            self.logger.log_trade(order)
            self.risk_guard.record_trade(order.pnl, df.index[-1])
            return True
        
        # Check take profit
        if self.broker.check_take_profit(order_id, current_price):
            print(f"✓ Take profit hit at {current_price:.2f}")
            self.broker.close_order(order_id, current_price, "TP")
            
            order = self.broker.order_manager.get_order_by_id(order_id)
            self.logger.log_trade(order)
            self.risk_guard.record_trade(order.pnl, df.index[-1])
            return True
        
        return False
    
    def print_status(self) -> None:
        """Print current system status."""
        balance = self.broker.get_balance()
        risk_metrics = self.risk_manager.get_risk_metrics()
        stats = self.logger.get_trades_summary()
        
        print("\n" + "="*60)
        print("TRADING SYSTEM STATUS")
        print("="*60)
        print(f"Balance:           ${balance:,.2f}")
        print(f"Drawdown:          {risk_metrics.current_drawdown_percent:.2f}%")
        print(f"Trades Today:      {risk_metrics.trades_today}/{self.risk_config.max_trades_per_day}")
        print(f"Can Trade:         {'✓ Yes' if risk_metrics.can_trade else '✗ No'}")
        
        if stats:
            print(f"\nTrade Statistics:")
            print(f"  Total Trades:    {stats.get('total_trades', 0)}")
            print(f"  Win Rate:        {stats.get('win_rate', 0):.1f}%")
            print(f"  Profit Factor:   {stats.get('profit_factor', 0):.2f}")
            print(f"  Total PnL:       ${stats.get('total_pnl', 0):,.2f}")
        
        print("="*60 + "\n")
    
    def run_once(self) -> None:
        """
        Run one complete trading cycle:
        1. Fetch data
        2. Generate signal
        3. Request approval
        4. Execute if approved
        5. Monitor trade
        """
        print("\n" + "="*60)
        print(f"TRADING CYCLE - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        # Fetch data
        df = self.fetch_market_data(period="7d")
        if df.empty:
            return
        
        # Generate signal
        signal = self.generate_signal(df)
        if signal is None:
            print("⚠️  No signal generated")
            self.print_status()
            return
        
        print(f"\n✓ Signal generated: {signal.direction}")
        
        # Request approval
        response = self.request_user_approval(signal)
        
        if response == "QUIT":
            print("👋 System shutting down...")
            self.is_running = False
            return
        
        if response != "APPROVE":
            print("❌ Signal rejected by user")
            self.print_status()
            return
        
        # Execute trade
        order_id = self.execute_trade(signal)
        if not order_id:
            print("❌ Failed to execute trade")
            return
        
        # Monitor trade (in real system, this would run continuously)
        print("\n📊 Monitoring trade...")
        self.monitor_trade(order_id, df)
        
        # Print status
        self.print_status()
