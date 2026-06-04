"""
Run walk-forward validation for XAUUSD.

Defaults are sized for the currently available Yahoo 60-day intraday dataset.
For deeper research, use more historical data and larger windows, for example:

    python walk_forward.py --train-days 180 --test-days 30 --step-days 30
"""

import argparse

from config import EXECUTION_CONFIG, RISK_CONFIG, RISK_GUARD_CONFIG, STRATEGY_CONFIG
from data import fetch_gold_data
from validation.walk_forward import WalkForwardConfig, WalkForwardEvaluator


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="Run walk-forward validation")
    parser.add_argument("--period", default="60d")
    parser.add_argument("--interval", default="15m")
    parser.add_argument("--train-days", type=int, default=30)
    parser.add_argument("--test-days", type=int, default=10)
    parser.add_argument("--step-days", type=int, default=10)
    parser.add_argument("--min-test-trades", type=int, default=5)
    parser.add_argument("--allow-partial-test", action="store_true")
    parser.add_argument("--output-dir", default="logs/walk_forward")
    return parser.parse_args()


def main() -> None:
    """Run walk-forward validation."""
    args = parse_args()

    print("\n" + "=" * 60)
    print("XAUUSD WALK-FORWARD VALIDATION")
    print("=" * 60 + "\n")

    df = fetch_gold_data(symbol="GC=F", interval=args.interval, period=args.period)
    if df.empty:
        print("Failed to fetch walk-forward data")
        return

    evaluator = WalkForwardEvaluator(
        strategy_config=STRATEGY_CONFIG,
        risk_config=RISK_CONFIG,
        risk_guard_config=RISK_GUARD_CONFIG,
        execution_config=EXECUTION_CONFIG,
    )
    config = WalkForwardConfig(
        train_days=args.train_days,
        test_days=args.test_days,
        step_days=args.step_days,
        min_trades_per_test=args.min_test_trades,
        allow_partial_test=args.allow_partial_test,
        output_dir=args.output_dir,
    )

    try:
        result = evaluator.run(df, config)
    except ValueError as exc:
        print(str(exc))
        return

    stability = result["stability"]
    print("\n" + "=" * 60)
    print("WALK-FORWARD DECISION")
    print("=" * 60)
    print(f"Windows:           {result['windows']}")
    print(f"System Status:     {stability['system_status']}")
    print(f"Overfit Risk:      {stability['overfit_risk']}")
    print(f"Consistency Score: {stability['consistency_score']}")
    print(f"Warnings:          {stability['warnings']}")
    print("\nReports:")
    for name, path in result["paths"].items():
        print(f"  {name}: {path}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
