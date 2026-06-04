"""
Professional validation runner.

Runs chronological in-sample / out-of-sample checks so strategy quality is
judged on unseen data, not only on the period used to tune filters.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

import pandas as pd

from backtesting import BacktestEngine
from config import EXECUTION_CONFIG, RISK_CONFIG, RISK_GUARD_CONFIG, STRATEGY_CONFIG
from data import fetch_gold_data


@dataclass
class ValidationConfig:
    """Configuration wrapper used by BacktestEngine."""

    strategy: object
    risk: object
    risk_guard: object
    execution: object


def _run_segment(name: str, df: pd.DataFrame, config: ValidationConfig) -> Dict:
    """Run one validation segment and return normalized metrics."""
    engine = BacktestEngine(config, log_dir=f"logs/validation/{name}")
    results = engine.run(df, auto_approve=True)
    results["segment"] = name
    results["bars"] = len(df)
    return results


def _pass_fail(results: Dict, segment: str) -> str:
    """Strict but realistic validation gate."""
    if results.get("total_trades", 0) < 5:
        return "FAIL_LOW_SAMPLE"
    if results.get("profit_factor", 0) < 1.30:
        return "FAIL_PROFIT_FACTOR"
    if results.get("expectancy", 0) <= 0:
        return "FAIL_EXPECTANCY"
    if results.get("max_drawdown_percent", 100) > 12:
        return "FAIL_DRAWDOWN"
    if segment == "out_of_sample" and results.get("win_rate", 0) < 45:
        return "FAIL_WIN_RATE"
    return "PASS"


def _write_summary(rows: List[Dict]) -> Path:
    """Write a compact validation summary."""
    output_dir = Path("logs/validation")
    output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = output_dir / "summary.csv"
    
    summary = pd.DataFrame(rows)
    columns = [
        "segment",
        "status",
        "bars",
        "date_range",
        "total_trades",
        "win_rate",
        "profit_factor",
        "expectancy",
        "total_pnl",
        "max_drawdown_percent",
        "max_consecutive_losses",
        "return_percent",
        "final_balance",
    ]
    summary[columns].to_csv(summary_path, index=False)
    return summary_path


def main() -> None:
    """Run professional validation."""
    print("\n" + "=" * 60)
    print("XAUUSD PROFESSIONAL VALIDATION")
    print("=" * 60 + "\n")
    
    config = ValidationConfig(
        strategy=STRATEGY_CONFIG,
        risk=RISK_CONFIG,
        risk_guard=RISK_GUARD_CONFIG,
        execution=EXECUTION_CONFIG,
    )
    
    print("Fetching validation data...")
    df = fetch_gold_data(symbol="GC=F", interval="15m", period="60d")
    if df.empty:
        print("Failed to fetch validation data")
        return
    
    split_index = int(len(df) * 0.70)
    segments = {
        "in_sample": df.iloc[:split_index].copy(),
        "out_of_sample": df.iloc[split_index:].copy(),
        "full_sample": df.copy(),
    }
    
    rows = []
    for name, segment_df in segments.items():
        print(f"\nRunning {name.replace('_', ' ')} validation...")
        results = _run_segment(name, segment_df, config)
        results["status"] = _pass_fail(results, name)
        rows.append(results)
        
        print(
            f"{name}: {results['status']} | "
            f"trades={results.get('total_trades', 0)} | "
            f"win={results.get('win_rate', 0):.1f}% | "
            f"pf={results.get('profit_factor', 0):.2f} | "
            f"exp=${results.get('expectancy', 0):.2f} | "
            f"dd={results.get('max_drawdown_percent', 0):.2f}%"
        )
    
    summary_path = _write_summary(rows)
    oos_status = next(row["status"] for row in rows if row["segment"] == "out_of_sample")
    
    print("\n" + "=" * 60)
    print("VALIDATION DECISION")
    print("=" * 60)
    if oos_status == "PASS":
        print("Paper-trading candidate. Do not go live yet.")
    else:
        print("Research only. Out-of-sample validation did not pass.")
    print(f"Summary: {summary_path}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
