"""Session and manual news-window filters."""

from dataclasses import dataclass

import pandas as pd


@dataclass
class SessionFilter:
    """Allows trades only in configured liquid sessions."""

    config: object

    def evaluate(self, timestamp) -> tuple:
        """Return allowed flag and reasons."""
        ts = pd.Timestamp(timestamp)
        hour = ts.hour
        reasons = []

        if hour in self.config.rollover_hours_utc:
            reasons.append(f"rollover hour blocked: {hour}:00 UTC")

        in_session = any(
            start <= hour < end for start, end in self.config.allowed_sessions_utc
        )
        if not in_session:
            reasons.append(f"outside allowed London/NY sessions: {hour}:00 UTC")

        for name, start, end in self.config.manual_news_windows_utc:
            start_ts = pd.Timestamp(start)
            end_ts = pd.Timestamp(end)
            if start_ts <= ts <= end_ts:
                reasons.append(f"manual news block active: {name}")

        return len(reasons) == 0, reasons
