"""
Risk management system.
Tracks drawdown, max trades per day, cooldown periods, etc.
"""

from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import List


@dataclass
class Trade:
    """Represents a completed trade."""
    entry_time: datetime
    exit_time: datetime
    direction: str  # "BUY" or "SELL"
    entry_price: float
    exit_price: float
    position_size: float
    pnl: float
    pnl_percent: float


@dataclass
class RiskMetrics:
    """Current risk metrics."""
    current_drawdown_percent: float
    max_drawdown_percent: float
    trades_today: int
    last_trade_time: datetime = None
    can_trade: bool = True
    reason: str = ""


class RiskManager:
    """Manages risk constraints and tracks trading activity."""
    
    def __init__(self, config):
        """
        Initialize risk manager.
        
        Args:
            config: RiskConfig object
        """
        self.config = config
        self.trades: List[Trade] = []
        self.peak_balance = 0.0
        self.current_balance = 0.0
    
    def update_balance(self, balance: float) -> None:
        """Update current account balance."""
        self.current_balance = balance
        if balance > self.peak_balance:
            self.peak_balance = balance
    
    def add_trade(self, trade: Trade) -> None:
        """Record a completed trade."""
        self.trades.append(trade)
    
    def get_risk_metrics(self) -> RiskMetrics:
        """
        Calculate current risk metrics.
        
        Returns:
            RiskMetrics object
        """
        # Calculate drawdown
        current_dd = self._calculate_drawdown()
        max_dd = self._calculate_max_drawdown()
        
        # Count trades today
        trades_today = self._count_trades_today()
        
        # Check if we can trade
        can_trade = True
        reason = ""
        
        if current_dd > self.config.max_drawdown_percent:
            can_trade = False
            reason = f"Drawdown {current_dd:.1f}% exceeds max {self.config.max_drawdown_percent}%"
        
        if trades_today >= self.config.max_trades_per_day:
            can_trade = False
            reason = f"Max trades per day ({self.config.max_trades_per_day}) reached"
        
        if not self._check_cooldown():
            can_trade = False
            reason = f"Cooldown period active ({self.config.cooldown_minutes} min)"
        
        return RiskMetrics(
            current_drawdown_percent=current_dd,
            max_drawdown_percent=max_dd,
            trades_today=trades_today,
            last_trade_time=self._get_last_trade_time(),
            can_trade=can_trade,
            reason=reason,
        )
    
    def _calculate_drawdown(self) -> float:
        """Calculate current drawdown percentage."""
        if self.peak_balance == 0:
            return 0.0
        
        drawdown = (self.peak_balance - self.current_balance) / self.peak_balance * 100
        return max(0.0, drawdown)
    
    def _calculate_max_drawdown(self) -> float:
        """Calculate maximum drawdown from peak."""
        if not self.trades:
            return 0.0
        
        max_dd = 0.0
        peak = self.peak_balance
        
        for trade in self.trades:
            balance_after_trade = self.current_balance + trade.pnl
            dd = (peak - balance_after_trade) / peak * 100
            max_dd = max(max_dd, dd)
            peak = max(peak, balance_after_trade)
        
        return max_dd
    
    def _count_trades_today(self) -> int:
        """Count number of trades executed today."""
        today = datetime.now().date()
        return sum(
            1 for trade in self.trades
            if trade.entry_time.date() == today
        )
    
    def _get_last_trade_time(self) -> datetime:
        """Get timestamp of last trade."""
        if not self.trades:
            return None
        return self.trades[-1].exit_time
    
    def _check_cooldown(self) -> bool:
        """Check if cooldown period has elapsed since last trade."""
        if not self.trades:
            return True
        
        last_trade_time = self._get_last_trade_time()
        cooldown_end = last_trade_time + timedelta(minutes=self.config.cooldown_minutes)
        
        return datetime.now() >= cooldown_end
    
    def get_trading_stats(self) -> dict:
        """
        Calculate trading statistics.
        
        Returns:
            Dictionary with stats
        """
        if not self.trades:
            return {
                "total_trades": 0,
                "win_rate": 0.0,
                "profit_factor": 0.0,
                "total_pnl": 0.0,
                "avg_win": 0.0,
                "avg_loss": 0.0,
            }
        
        wins = [t for t in self.trades if t.pnl > 0]
        losses = [t for t in self.trades if t.pnl < 0]
        
        total_pnl = sum(t.pnl for t in self.trades)
        total_wins = sum(t.pnl for t in wins) if wins else 0
        total_losses = abs(sum(t.pnl for t in losses)) if losses else 0
        
        win_rate = len(wins) / len(self.trades) * 100 if self.trades else 0
        profit_factor = total_wins / total_losses if total_losses > 0 else 0
        
        return {
            "total_trades": len(self.trades),
            "win_rate": win_rate,
            "profit_factor": profit_factor,
            "total_pnl": total_pnl,
            "avg_win": total_wins / len(wins) if wins else 0,
            "avg_loss": total_losses / len(losses) if losses else 0,
            "consecutive_losses": self._count_consecutive_losses(),
        }
    
    def _count_consecutive_losses(self) -> int:
        """Count consecutive losing trades."""
        if not self.trades:
            return 0
        
        count = 0
        for trade in reversed(self.trades):
            if trade.pnl < 0:
                count += 1
            else:
                break
        
        return count
