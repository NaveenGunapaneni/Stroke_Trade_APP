"""
Backtesting engine for strategy validation.
Simulates trading on historical data.
"""

import pandas as pd
from pathlib import Path
from typing import List, Dict

from indicators import add_all_indicators, add_structure_levels
from strategy import SignalGenerator
from risk import PositionSizer, RiskManager
from execution import PaperBroker
from trade_logging import TradeLogger
from risk_guard import DecisionEngine


class BacktestEngine:
    """Backtesting engine for strategy validation."""
    
    def __init__(self, config, log_dir: str = "logs/backtest"):
        """
        Initialize backtest engine.
        
        Args:
            config: Configuration object with strategy, risk, execution configs
        """
        self.config = config
        self.signal_generator = SignalGenerator(config.strategy)
        self.position_sizer = PositionSizer(config.risk)
        self.risk_manager = RiskManager(config.risk)
        self.broker = PaperBroker(config.execution.account_balance)
        self.risk_guard = DecisionEngine(
            getattr(config, "risk_guard", config.risk),
            config.execution.account_balance,
        )
        self.log_dir = Path(log_dir)
        self._reset_backtest_logs()
        self.logger = TradeLogger(str(self.log_dir))
        
        self.trades: List[Dict] = []
        self.signals: List[Dict] = []
    
    def _reset_backtest_logs(self) -> None:
        """Clear previous backtest CSVs so metrics describe only the current run."""
        for filename in ["trades.csv", "signals.csv"]:
            path = self.log_dir / filename
            if path.exists():
                path.unlink()
    
    def run(
        self,
        df: pd.DataFrame,
        auto_approve: bool = True,
    ) -> Dict:
        """
        Run backtest on historical data.
        
        Args:
            df: Historical OHLCV dataframe
            auto_approve: Automatically approve all signals (for backtesting)
        
        Returns:
            Dictionary with backtest results
        """
        print(f"🔄 Running backtest on {len(df)} bars...")
        
        # Prepare data
        df = add_all_indicators(df, self.config.strategy)
        df = add_structure_levels(df, self.config.strategy.lookback_structure)
        
        open_orders = {}  # Track open orders by index
        
        # Iterate through bars
        for i in range(len(df)):
            current_bar = df.iloc[i]
            
            # Check if any open orders should be closed
            orders_to_close = []
            for idx, order_id in open_orders.items():
                order = self.broker.order_manager.get_order_by_id(order_id)
                if order:
                    hit_sl = (
                        current_bar["low"] <= order.stop_loss
                        if order.direction == "BUY"
                        else current_bar["high"] >= order.stop_loss
                    )
                    hit_tp = (
                        current_bar["high"] >= order.take_profit
                        if order.direction == "BUY"
                        else current_bar["low"] <= order.take_profit
                    )
                    
                    # Conservative assumption: if both are touched in one candle, SL hits first.
                    if hit_sl:
                        self.broker.close_order(order_id, order.stop_loss, "SL")
                        self.logger.log_trade(order)
                        self.risk_guard.record_trade(order.pnl, current_bar.name)
                        orders_to_close.append(idx)
                    elif hit_tp:
                        self.broker.close_order(order_id, order.take_profit, "TP")
                        self.logger.log_trade(order)
                        self.risk_guard.record_trade(order.pnl, current_bar.name)
                        orders_to_close.append(idx)
            
            # Remove closed orders
            for idx in orders_to_close:
                del open_orders[idx]
            
            if open_orders:
                continue
            
            # Generate signal
            df_slice = df.iloc[:i+1]
            signal = self.signal_generator.generate_signal(
                df=df_slice,
                position_size=1.0,  # Will be adjusted by position sizer
                risk_reward_ratio=2.0,
            )
            
            if signal is None:
                continue
            
            guard_decision = self.risk_guard.evaluate(
                signal=signal,
                df=df_slice,
                current_balance=self.broker.get_balance(),
                timestamp=df.index[i],
            )
            if not guard_decision.approved:
                self.logger.log_signal(signal, user_action="RISK_GUARD_REJECT")
                continue
            
            # Check risk constraints
            risk_metrics = self.risk_manager.get_risk_metrics()
            if not risk_metrics.can_trade:
                continue
            
            # Calculate position size
            position_size_obj = self.position_sizer.calculate_position_size(
                account_balance=self.broker.get_balance(),
                entry_price=signal.entry_price,
                stop_loss=signal.stop_loss,
                take_profit=signal.take_profit,
            )
            
            if not self.position_sizer.validate_position_size(position_size_obj):
                continue
            
            signal.position_size = position_size_obj.units
            
            # Place order
            order = self.broker.place_order(
                symbol=self.config.execution.symbol,
                direction=signal.direction,
                entry_price=signal.entry_price,
                stop_loss=signal.stop_loss,
                take_profit=signal.take_profit,
                position_size=position_size_obj.units,
            )
            
            open_orders[i] = order.order_id
            self.logger.log_signal(signal, user_action="AUTO_APPROVE")
        
        # Close any remaining open orders at last price
        last_price = df.iloc[-1]["close"]
        for order_id in list(open_orders.values()):
            order = self.broker.order_manager.get_order_by_id(order_id)
            if order and order.status.value == "OPEN":
                self.broker.close_order(order_id, last_price, "END_OF_BACKTEST")
                self.logger.log_trade(order)
                self.risk_guard.record_trade(order.pnl, df.index[-1])
        
        # Calculate results
        results = self._calculate_results(df)
        
        return results
    
    def _calculate_results(self, df: pd.DataFrame) -> Dict:
        """
        Calculate backtest results and metrics.
        
        Args:
            df: Historical dataframe
        
        Returns:
            Dictionary with results
        """
        trades = self.logger.get_trades_summary()
        
        # Calculate additional metrics
        all_orders = self.broker.order_manager.get_all_orders()
        pnls = [o.pnl for o in all_orders if o.exit_price is not None]
        
        if not pnls:
            return {
                "status": "No trades executed",
                "total_trades": 0,
            }
        
        # Drawdown calculation
        cumulative_pnl = 0
        peak = 0
        max_dd = 0
        max_consecutive_losses = 0
        current_consecutive_losses = 0
        
        for pnl in pnls:
            cumulative_pnl += pnl
            if cumulative_pnl > peak:
                peak = cumulative_pnl
            dd = peak - cumulative_pnl
            if dd > max_dd:
                max_dd = dd
            
            if pnl < 0:
                current_consecutive_losses += 1
            else:
                current_consecutive_losses = 0
            max_consecutive_losses = max(max_consecutive_losses, current_consecutive_losses)
        
        expectancy = sum(pnls) / len(pnls)
        initial_balance = self.config.execution.account_balance
        
        # Return metrics
        self._write_validation_report()
        
        return {
            "status": "Backtest completed",
            "date_range": f"{df.index[0]} to {df.index[-1]}",
            "total_trades": trades.get("total_trades", 0),
            "winning_trades": trades.get("winning_trades", 0),
            "losing_trades": trades.get("losing_trades", 0),
            "win_rate": trades.get("win_rate", 0),
            "profit_factor": trades.get("profit_factor", 0),
            "total_pnl": trades.get("total_pnl", 0),
            "avg_win": trades.get("avg_win", 0),
            "avg_loss": trades.get("avg_loss", 0),
            "expectancy": expectancy,
            "max_drawdown": max_dd,
            "max_drawdown_percent": (max_dd / initial_balance) * 100,
            "max_consecutive_losses": max_consecutive_losses,
            "final_balance": self.broker.get_balance(),
            "return_percent": ((self.broker.get_balance() - initial_balance) / initial_balance) * 100,
        }
    
    def _write_validation_report(self) -> None:
        """Write setup, direction, momentum, and hour breakdowns for signal review."""
        signals_path = self.log_dir / "signals.csv"
        trades_path = self.log_dir / "trades.csv"
        report_path = self.log_dir / "validation_report.csv"
        
        if not signals_path.exists() or not trades_path.exists():
            return
        
        signals = pd.read_csv(signals_path)
        trades = pd.read_csv(trades_path)
        if signals.empty or trades.empty:
            return
        signals = signals[signals["user_action"] == "AUTO_APPROVE"].reset_index(drop=True)
        if signals.empty:
            return
        
        merged = signals.join(trades[["pnl"]])
        merged["win"] = merged["pnl"].astype(float) > 0
        merged["timestamp"] = pd.to_datetime(merged["timestamp"], errors="coerce")
        merged["hour"] = merged["timestamp"].dt.hour
        
        reports = []
        for label, column in [
            ("structure", "structure"),
            ("direction", "direction"),
            ("momentum", "momentum"),
            ("hour", "hour"),
        ]:
            grouped = merged.groupby(column).agg(
                trades=("pnl", "count"),
                win_rate=("win", "mean"),
                total_pnl=("pnl", "sum"),
                avg_pnl=("pnl", "mean"),
            )
            grouped.insert(0, "dimension", label)
            grouped = grouped.reset_index().rename(columns={column: "value"})
            reports.append(grouped)
        
        pd.concat(reports, ignore_index=True).to_csv(report_path, index=False)
    
    def print_results(self, results: Dict) -> None:
        """
        Print backtest results in formatted table.
        
        Args:
            results: Results dictionary from run()
        """
        print("\n" + "="*60)
        print("BACKTEST RESULTS")
        print("="*60)
        
        if results.get("status") == "No trades executed":
            print("⚠️  No trades executed during backtest")
            return
        
        print(f"Date Range:        {results.get('date_range', 'N/A')}")
        print(f"Total Trades:      {results.get('total_trades', 0)}")
        print(f"Winning Trades:    {results.get('winning_trades', 0)}")
        print(f"Losing Trades:     {results.get('losing_trades', 0)}")
        print(f"Win Rate:          {results.get('win_rate', 0):.1f}%")
        print(f"Profit Factor:     {results.get('profit_factor', 0):.2f}")
        print(f"Total PnL:         ${results.get('total_pnl', 0):,.2f}")
        print(f"Avg Win:           ${results.get('avg_win', 0):,.2f}")
        print(f"Avg Loss:          ${results.get('avg_loss', 0):,.2f}")
        print(f"Expectancy:        ${results.get('expectancy', 0):,.2f}")
        print(f"Max Drawdown:      ${results.get('max_drawdown', 0):,.2f}")
        print(f"Max Drawdown %:    {results.get('max_drawdown_percent', 0):.2f}%")
        print(f"Max Loss Streak:   {results.get('max_consecutive_losses', 0)}")
        print(f"Final Balance:     ${results.get('final_balance', 0):,.2f}")
        print(f"Return:            {results.get('return_percent', 0):.2f}%")
        print("="*60 + "\n")
