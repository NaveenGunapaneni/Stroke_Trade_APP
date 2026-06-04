"""Walk-forward validation evaluator."""

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

import pandas as pd

from backtesting import BacktestEngine

from .regime_analysis import (
    classify_trade_regimes,
    prepare_regime_data,
    summarize_by_regime,
)
from .reporting import write_reports
from .splitter import split_walk_forward
from .stability import analyze_stability, evaluate_window_status, normalize_result


@dataclass
class WalkForwardConfig:
    """Walk-forward validation settings."""

    train_days: int = 180
    test_days: int = 30
    step_days: int = 30
    min_trades_per_test: int = 5
    allow_partial_test: bool = False
    output_dir: str = "logs/walk_forward"


class WalkForwardEvaluator:
    """Quantitative research validator for walk-forward robustness."""

    def __init__(self, strategy_config, risk_config, risk_guard_config, execution_config):
        self.strategy_config = strategy_config
        self.risk_config = risk_config
        self.risk_guard_config = risk_guard_config
        self.execution_config = execution_config

    def _engine_config(self):
        @dataclass
        class EngineConfig:
            strategy: object
            risk: object
            risk_guard: object
            execution: object

        return EngineConfig(
            strategy=self.strategy_config,
            risk=self.risk_config,
            risk_guard=self.risk_guard_config,
            execution=self.execution_config,
        )

    def _run_segment(
        self,
        window_id: int,
        segment: str,
        df: pd.DataFrame,
        output_dir: Path,
    ) -> Dict:
        log_dir = output_dir / f"window_{window_id:03d}_{segment}"
        engine = BacktestEngine(self._engine_config(), log_dir=str(log_dir))
        result = normalize_result(engine.run(df, auto_approve=True))

        result.update(
            {
                "window_id": window_id,
                "segment": segment,
                "start": df.index[0],
                "end": df.index[-1],
                "bars": len(df),
                "log_dir": str(log_dir),
            }
        )

        if segment == "test":
            result["status"] = evaluate_window_status(
                result,
                min_trades=self.current_config.min_trades_per_test,
            )
        else:
            result["status"] = "MEASURED"

        prepared = prepare_regime_data(df, self.strategy_config)
        regime_trades = classify_trade_regimes(
            prepared_df=prepared,
            signals_path=log_dir / "signals.csv",
            trades_path=log_dir / "trades.csv",
            risk_guard_config=self.risk_guard_config,
            window_id=window_id,
            segment=segment,
            starting_balance=self.execution_config.account_balance,
        )

        return result, regime_trades

    def run(self, df: pd.DataFrame, config: WalkForwardConfig) -> Dict:
        """Run walk-forward validation and write reports."""
        self.current_config = config
        output_dir = Path(config.output_dir)
        windows = split_walk_forward(
            df=df,
            train_days=config.train_days,
            test_days=config.test_days,
            step_days=config.step_days,
            allow_partial_test=config.allow_partial_test,
        )

        if not windows:
            raise ValueError(
                "No walk-forward windows available. Reduce train_days/test_days or provide more data."
            )

        window_rows: List[Dict] = []
        regime_trade_rows: List[pd.DataFrame] = []

        for window in windows:
            train_result, train_regimes = self._run_segment(
                window.window_id,
                "train",
                window.train_df,
                output_dir,
            )
            test_result, test_regimes = self._run_segment(
                window.window_id,
                "test",
                window.test_df,
                output_dir,
            )

            window_rows.extend([train_result, test_result])
            regime_trade_rows.extend([train_regimes, test_regimes])

        window_df = pd.DataFrame(window_rows)
        regime_trades = (
            pd.concat([frame for frame in regime_trade_rows if not frame.empty], ignore_index=True)
            if any(not frame.empty for frame in regime_trade_rows)
            else pd.DataFrame()
        )
        regime_summary = summarize_by_regime(regime_trades)
        stability = analyze_stability(window_df)
        report_paths = write_reports(
            output_dir=output_dir,
            window_rows=window_df,
            regime_rows=regime_summary,
            equity_rows=regime_trades,
            stability=stability,
        )

        return {
            "windows": len(windows),
            "stability": stability,
            "paths": report_paths,
            "window_rows": window_df,
            "regime_rows": regime_summary,
            "equity_rows": regime_trades,
        }
