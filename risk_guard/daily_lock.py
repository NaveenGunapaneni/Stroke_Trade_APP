"""Daily loss and consecutive loss locks."""

from dataclasses import dataclass, field
from datetime import timedelta
from typing import Dict, Optional

import pandas as pd


@dataclass
class DailyLossLock:
    """Tracks realized daily loss and losing streak limits."""

    config: object
    starting_balance: float
    daily_pnl: Dict[object, float] = field(default_factory=dict)
    consecutive_losses: int = 0
    locked_until: Optional[pd.Timestamp] = None

    def record_trade(self, pnl: float, timestamp) -> None:
        """Record a completed trade for daily and streak protection."""
        ts = pd.Timestamp(timestamp)
        trade_date = ts.date()
        self.daily_pnl[trade_date] = self.daily_pnl.get(trade_date, 0.0) + pnl

        if pnl < 0:
            self.consecutive_losses += 1
        else:
            self.consecutive_losses = 0

        if self.consecutive_losses >= self.config.max_consecutive_losses:
            self.locked_until = ts + timedelta(
                minutes=self.config.loss_streak_cooldown_minutes
            )

    def evaluate(self, timestamp) -> tuple:
        """Return allowed flag and rejection reasons."""
        ts = pd.Timestamp(timestamp)
        reasons = []

        if self.locked_until is not None and ts < self.locked_until:
            reasons.append(
                f"loss streak lock active until {self.locked_until.isoformat()}"
            )

        today_pnl = self.daily_pnl.get(ts.date(), 0.0)
        daily_loss_pct = abs(min(0.0, today_pnl)) / self.starting_balance * 100
        if daily_loss_pct >= self.config.max_daily_loss_pct:
            reasons.append(
                f"daily loss {daily_loss_pct:.2f}% reached max {self.config.max_daily_loss_pct:.2f}%"
            )

        if self.consecutive_losses >= self.config.max_consecutive_losses:
            reasons.append(
                f"consecutive losses {self.consecutive_losses} reached max {self.config.max_consecutive_losses}"
            )

        return len(reasons) == 0, reasons
