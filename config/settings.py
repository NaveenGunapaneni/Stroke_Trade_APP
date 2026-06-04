"""
Central configuration for the trading system.
All settings in one place for easy management.
"""

from dataclasses import dataclass
from typing import Literal, Tuple


@dataclass
class RiskConfig:
    """Risk management parameters."""
    risk_per_trade: float = 0.02  # 2% risk per trade
    max_trades_per_day: int = 5
    max_drawdown_percent: float = 10.0  # Stop trading if drawdown > 10%
    cooldown_minutes: int = 30  # Minutes between trades
    atr_multiplier_sl: float = 1.5  # Stop loss = ATR * multiplier
    atr_multiplier_tp: float = 3.0  # Take profit = ATR * multiplier


@dataclass
class RiskGuardConfig:
    """Professional trade eligibility controls."""
    max_daily_loss_pct: float = 3.0
    max_consecutive_losses: int = 3
    loss_streak_cooldown_minutes: int = 180
    large_loss_pct: float = 1.5
    large_loss_cooldown_minutes: int = 120
    abnormal_volatility_cooldown_minutes: int = 60
    allowed_sessions_utc: Tuple[Tuple[int, int], ...] = ((7, 11), (12, 20))
    rollover_hours_utc: Tuple[int, ...] = (21, 22)
    min_signal_quality: int = 75
    weak_signal_quality: int = 60
    allowed_regimes: Tuple[str, ...] = ("trending",)
    min_regime_trend_strength_atr: float = 0.20
    low_volatility_atr_percentile: float = 0.20
    high_volatility_atr_percentile: float = 0.90
    compression_lookback: int = 20
    max_compression_atr: float = 2.0
    manual_news_windows_utc: Tuple[Tuple[str, str, str], ...] = ()


@dataclass
class StrategyConfig:
    """Strategy parameters."""
    ema_fast: int = 20
    ema_slow: int = 50
    rsi_period: int = 14
    atr_period: int = 14
    atr_multiplier_sl: float = 1.5  # Stop loss = ATR * multiplier
    atr_multiplier_tp: float = 3.0  # Take profit = ATR * multiplier
    lookback_structure: int = 50  # Bars for key level detection
    min_confluence_score: float = 0.60  # Minimum confluence for signal
    min_trend_strength_atr: float = 0.20  # EMA separation measured in ATR
    min_atr_percentile: float = 0.20  # Avoid dead volatility
    max_atr_percentile: float = 0.90  # Avoid extreme volatility spikes
    session_start_utc: int = 7  # London activity window start
    session_end_utc: int = 20  # NY activity window end
    blocked_session_hours_utc: Tuple[int, ...] = (7, 8, 9, 10, 15)
    higher_tf_confirmation: bool = True  # Require higher TF confirmation


@dataclass
class ExecutionConfig:
    """Execution parameters."""
    broker: Literal["mt5", "paper"] = "paper"  # "mt5" or "paper" for backtesting
    symbol: str = "XAUUSD"
    timeframe: Literal["15m", "1h", "4h", "1d"] = "15m"
    account_balance: float = 10000.0  # Starting balance for paper trading
    slippage_pips: float = 2.0


@dataclass
class NotificationConfig:
    """Notification parameters."""
    method: Literal["cli", "telegram"] = "cli"
    telegram_token: str = ""  # Set via environment variable
    telegram_chat_id: str = ""  # Set via environment variable
    log_to_file: bool = True
    log_dir: str = "logs"


@dataclass
class BacktestConfig:
    """Backtesting parameters."""
    start_date: str = "2024-01-01"
    end_date: str = "2025-01-01"
    initial_balance: float = 10000.0
    commission_per_trade: float = 5.0  # USD per trade


# Global configuration instances
RISK_CONFIG = RiskConfig()
RISK_GUARD_CONFIG = RiskGuardConfig()
STRATEGY_CONFIG = StrategyConfig()
EXECUTION_CONFIG = ExecutionConfig()
NOTIFICATION_CONFIG = NotificationConfig()
BACKTEST_CONFIG = BacktestConfig()


def get_config():
    """Return all configs as a dict."""
    return {
        "risk": RISK_CONFIG,
        "risk_guard": RISK_GUARD_CONFIG,
        "strategy": STRATEGY_CONFIG,
        "execution": EXECUTION_CONFIG,
        "notification": NOTIFICATION_CONFIG,
        "backtest": BACKTEST_CONFIG,
    }
