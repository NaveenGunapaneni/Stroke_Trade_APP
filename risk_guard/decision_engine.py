"""Pre-trade risk guard decision engine."""

from dataclasses import dataclass
from typing import List, Optional

from .cooldown import CooldownEngine
from .daily_lock import DailyLossLock
from .regime_filter import MarketRegime, RegimeFilter
from .session_filter import SessionFilter
from .signal_quality import SignalQualityScorer


@dataclass
class GuardDecision:
    """Risk guard decision output."""

    status: str
    reasons: List[str]
    signal_quality_score: int
    signal_quality_label: str
    market_regime: Optional[MarketRegime] = None

    @property
    def approved(self) -> bool:
        """True when the trade may proceed to human approval/execution."""
        return self.status == "APPROVED"

    def format(self) -> str:
        """Human-readable decision summary."""
        lines = [f"TRADE {self.status}"]
        lines.append(f"Signal Quality: {self.signal_quality_score}/100 ({self.signal_quality_label})")
        if self.market_regime is not None:
            lines.append(f"Market Regime: {self.market_regime.name}")
        lines.append("Reason:")
        for reason in self.reasons:
            lines.append(f"- {reason}")
        return "\n".join(lines)


class DecisionEngine:
    """Professional pre-trade gatekeeper."""

    def __init__(self, config, starting_balance: float):
        self.config = config
        self.starting_balance = starting_balance
        self.daily_lock = DailyLossLock(config, starting_balance)
        self.cooldown = CooldownEngine(config)
        self.session_filter = SessionFilter(config)
        self.regime_filter = RegimeFilter(config)
        self.signal_quality = SignalQualityScorer(config)

    def evaluate(self, signal, df, current_balance: float, timestamp=None) -> GuardDecision:
        """Approve or reject a strategy signal before execution."""
        ts = timestamp if timestamp is not None else signal.timestamp
        reasons = []
        approved = True

        allowed, daily_reasons = self.daily_lock.evaluate(ts)
        approved = approved and allowed
        reasons.extend(daily_reasons)

        allowed, cooldown_reasons = self.cooldown.evaluate(ts)
        approved = approved and allowed
        reasons.extend(cooldown_reasons)

        allowed, session_reasons = self.session_filter.evaluate(ts)
        approved = approved and allowed
        reasons.extend(session_reasons)

        allowed, regime_reasons, regime = self.regime_filter.evaluate(df)
        approved = approved and allowed
        reasons.extend(regime_reasons)

        score, label, quality_reasons = self.signal_quality.score(signal, df)
        if score < self.config.min_signal_quality:
            approved = False
            reasons.append(f"signal quality score {score} below required {self.config.min_signal_quality}")
        reasons.extend(quality_reasons)

        if approved:
            reasons.insert(0, "all risk guard checks passed")

        return GuardDecision(
            status="APPROVED" if approved else "REJECTED",
            reasons=reasons,
            signal_quality_score=score,
            signal_quality_label=label,
            market_regime=regime,
        )

    def record_trade(self, pnl: float, timestamp) -> None:
        """Feed closed trade results back into guard state."""
        self.daily_lock.record_trade(pnl, timestamp)
        self.cooldown.record_trade(pnl, timestamp, self.starting_balance)
