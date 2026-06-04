"""Regime-level attribution for walk-forward results."""

from typing import Dict, List

import pandas as pd

from indicators import add_all_indicators, add_structure_levels
from risk_guard import RegimeFilter


def _profit_factor(pnls: pd.Series) -> float:
    wins = pnls[pnls > 0].sum()
    losses = abs(pnls[pnls < 0].sum())
    return wins / losses if losses > 0 else float("inf")


def prepare_regime_data(df: pd.DataFrame, strategy_config) -> pd.DataFrame:
    """Add indicators required by the regime classifier."""
    prepared = add_all_indicators(df, strategy_config)
    return add_structure_levels(prepared, strategy_config.lookback_structure)


def classify_trade_regimes(
    prepared_df: pd.DataFrame,
    signals_path,
    trades_path,
    risk_guard_config,
    window_id: int,
    segment: str,
    starting_balance: float,
) -> pd.DataFrame:
    """Attach regime and segmented equity to executed trades."""
    signals_path = str(signals_path)
    trades_path = str(trades_path)
    signals = pd.read_csv(signals_path)
    trades = pd.read_csv(trades_path)
    if signals.empty or trades.empty:
        return pd.DataFrame()

    signals = signals[signals["user_action"] == "AUTO_APPROVE"].reset_index(drop=True)
    if signals.empty:
        return pd.DataFrame()

    joined = signals.join(trades[["pnl"]])
    classifier = RegimeFilter(risk_guard_config)
    rows: List[Dict] = []
    cumulative_pnl = 0.0

    for idx, row in joined.iterrows():
        timestamp = pd.Timestamp(row["timestamp"])
        history = prepared_df[prepared_df.index <= timestamp]
        if history.empty:
            regime = "unknown"
        else:
            regime = classifier.classify(history).name

        pnl = float(row["pnl"])
        cumulative_pnl += pnl
        rows.append(
            {
                "window_id": window_id,
                "segment": segment,
                "timestamp": timestamp,
                "regime": regime,
                "direction": row["direction"],
                "structure": row["structure"],
                "pnl": pnl,
                "cumulative_pnl": cumulative_pnl,
                "equity": starting_balance + cumulative_pnl,
            }
        )

    return pd.DataFrame(rows)


def summarize_by_regime(trades: pd.DataFrame) -> pd.DataFrame:
    """Summarize performance by market regime."""
    if trades.empty:
        return pd.DataFrame(
            columns=[
                "regime",
                "segment",
                "trades",
                "win_rate",
                "expectancy",
                "profit_factor",
                "total_pnl",
            ]
        )

    rows = []
    for (segment, regime), group in trades.groupby(["segment", "regime"]):
        pnls = group["pnl"].astype(float)
        rows.append(
            {
                "segment": segment,
                "regime": regime,
                "trades": len(group),
                "win_rate": (pnls > 0).mean() * 100,
                "expectancy": pnls.mean(),
                "profit_factor": _profit_factor(pnls),
                "total_pnl": pnls.sum(),
            }
        )
    return pd.DataFrame(rows)
