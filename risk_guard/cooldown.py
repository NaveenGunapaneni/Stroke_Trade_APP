"""Temporary no-trade cooldown engine."""

from dataclasses import dataclass
from datetime import timedelta
from typing import Optional

import pandas as pd


@dataclass
class CooldownEngine:
    """Applies temporary no-trade windows after risk events."""

    config: object
    cooldown_until: Optional[pd.Timestamp] = None
    reason: str = ""

    def trigger(self, timestamp, minutes: int, reason: str) -> None:
        """Start or extend a cooldown."""
        until = pd.Timestamp(timestamp) + timedelta(minutes=minutes)
        if self.cooldown_until is None or until > self.cooldown_until:
            self.cooldown_until = until
            self.reason = reason

    def record_trade(self, pnl: float, timestamp, starting_balance: float) -> None:
        """Trigger cooldown after unusually large realized losses."""
        loss_pct = abs(min(0.0, pnl)) / starting_balance * 100
        if loss_pct >= self.config.large_loss_pct:
            self.trigger(
                timestamp,
                self.config.large_loss_cooldown_minutes,
                f"large loss {loss_pct:.2f}% triggered cooldown",
            )

    def evaluate(self, timestamp) -> tuple:
        """Return allowed flag and rejection reasons."""
        ts = pd.Timestamp(timestamp)
        if self.cooldown_until is not None and ts < self.cooldown_until:
            return False, [f"{self.reason}; cooldown until {self.cooldown_until.isoformat()}"]
        return True, []
