"""
Trade logging system.
Logs all trades to CSV and database for analysis.
"""

import csv
import os
from datetime import datetime
from pathlib import Path
from typing import Optional
from execution.order_manager import Order


class TradeLogger:
    """Logs trades to CSV file."""
    
    def __init__(self, log_dir: str = "logs"):
        """
        Initialize trade logger.
        
        Args:
            log_dir: Directory to store log files
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Create trades log file
        self.trades_file = self.log_dir / "trades.csv"
        self._init_trades_file()
        
        # Create signals log file
        self.signals_file = self.log_dir / "signals.csv"
        self._init_signals_file()
    
    def _init_trades_file(self) -> None:
        """Initialize trades CSV file with headers."""
        if not self.trades_file.exists():
            with open(self.trades_file, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "timestamp",
                    "order_id",
                    "symbol",
                    "direction",
                    "entry_price",
                    "exit_price",
                    "position_size",
                    "stop_loss",
                    "take_profit",
                    "pnl",
                    "pnl_percent",
                    "entry_time",
                    "exit_time",
                    "duration_minutes",
                    "status",
                ])
    
    def _init_signals_file(self) -> None:
        """Initialize signals CSV file with headers."""
        if not self.signals_file.exists():
            with open(self.signals_file, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "timestamp",
                    "direction",
                    "entry_price",
                    "stop_loss",
                    "take_profit",
                    "position_size",
                    "confluence_score",
                    "trend",
                    "structure",
                    "momentum",
                    "user_action",
                ])
    
    def log_trade(self, order: Order) -> None:
        """
        Log a completed trade.
        
        Args:
            order: Order object
        """
        if order.exit_time is None:
            return
        
        duration = (order.exit_time - order.entry_time).total_seconds() / 60
        
        with open(self.trades_file, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().isoformat(),
                order.order_id,
                order.symbol,
                order.direction,
                f"{order.entry_price:.2f}",
                f"{order.exit_price:.2f}",
                f"{order.position_size:.2f}",
                f"{order.stop_loss:.2f}",
                f"{order.take_profit:.2f}",
                f"{order.pnl:.2f}",
                f"{order.pnl_percent:.2f}",
                order.entry_time.isoformat(),
                order.exit_time.isoformat(),
                f"{duration:.0f}",
                order.status.value,
            ])
    
    def log_signal(
        self,
        signal,
        user_action: str = "PENDING",
    ) -> None:
        """
        Log a trade signal.
        
        Args:
            signal: TradeSignal object
            user_action: User's action (APPROVE, REJECT, MODIFY)
        """
        with open(self.signals_file, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                signal.timestamp.isoformat(),
                signal.direction,
                f"{signal.entry_price:.2f}",
                f"{signal.stop_loss:.2f}",
                f"{signal.take_profit:.2f}",
                f"{signal.position_size:.2f}",
                f"{signal.confluence_score:.2f}",
                signal.current_trend,
                signal.structure_level,
                signal.momentum_signal,
                user_action,
            ])
    
    def get_trades_summary(self) -> dict:
        """
        Read trades log and calculate summary statistics.
        
        Returns:
            Dictionary with summary stats
        """
        if not self.trades_file.exists():
            return {}
        
        trades = []
        with open(self.trades_file, "r") as f:
            reader = csv.DictReader(f)
            trades = list(reader)
        
        if not trades:
            return {}
        
        pnls = [float(t["pnl"]) for t in trades]
        win_count = sum(1 for p in pnls if p > 0)
        loss_count = sum(1 for p in pnls if p < 0)
        
        total_pnl = sum(pnls)
        total_wins = sum(p for p in pnls if p > 0)
        total_losses = abs(sum(p for p in pnls if p < 0))
        
        return {
            "total_trades": len(trades),
            "winning_trades": win_count,
            "losing_trades": loss_count,
            "win_rate": (win_count / len(trades) * 100) if trades else 0,
            "total_pnl": total_pnl,
            "profit_factor": total_wins / total_losses if total_losses > 0 else float("inf"),
            "avg_win": total_wins / win_count if win_count > 0 else 0,
            "avg_loss": total_losses / loss_count if loss_count > 0 else 0,
        }
