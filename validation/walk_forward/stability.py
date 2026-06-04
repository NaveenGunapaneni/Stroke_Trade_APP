"""Stability and overfitting checks for walk-forward validation."""

from typing import Dict

import pandas as pd


def normalize_result(result: Dict) -> Dict:
    """Ensure missing no-trade result fields are present."""
    normalized = {
        "total_trades": 0,
        "win_rate": 0.0,
        "profit_factor": 0.0,
        "expectancy": 0.0,
        "total_pnl": 0.0,
        "max_drawdown_percent": 0.0,
        "max_consecutive_losses": 0,
        "return_percent": 0.0,
        "final_balance": 0.0,
    }
    normalized.update(result)
    return normalized


def evaluate_window_status(row: Dict, min_trades: int = 5) -> str:
    """Conservative pass/fail decision for one test window."""
    if row.get("total_trades", 0) < min_trades:
        return "FAIL_LOW_SAMPLE"
    if row.get("expectancy", 0) <= 0:
        return "FAIL_NEGATIVE_EXPECTANCY"
    if row.get("profit_factor", 0) < 1.25:
        return "FAIL_PROFIT_FACTOR"
    if row.get("max_drawdown_percent", 0) > 12:
        return "FAIL_DRAWDOWN_SPIKE"
    return "PASS"


def analyze_stability(rows: pd.DataFrame) -> Dict:
    """Compute cross-window stability metrics and final system status."""
    test_rows = rows[rows["segment"] == "test"].copy()
    train_rows = rows[rows["segment"] == "train"].copy()

    if test_rows.empty:
        return {
            "system_status": "Research only",
            "warnings": "No test windows available",
            "consistency_score": 0.0,
        }

    pass_rate = (test_rows["status"] == "PASS").mean() * 100
    positive_expectancy_rate = (test_rows["expectancy"] > 0).mean() * 100
    enough_trades_rate = (test_rows["total_trades"] >= 5).mean() * 100
    pf_std = test_rows["profit_factor"].replace(float("inf"), pd.NA).dropna().std()
    exp_std = test_rows["expectancy"].std()
    dd_max = test_rows["max_drawdown_percent"].max()

    consistency_score = round(
        0.40 * pass_rate
        + 0.30 * positive_expectancy_rate
        + 0.20 * enough_trades_rate
        + 0.10 * max(0.0, 100.0 - min(dd_max * 5, 100.0)),
        2,
    )

    warnings = []
    if enough_trades_rate < 70:
        warnings.append("too few trades across test windows")
    if positive_expectancy_rate < 70:
        warnings.append("expectancy unstable or negative")
    if pass_rate < 60:
        warnings.append("walk-forward pass rate too low")
    if pd.notna(pf_std) and pf_std > 1.5:
        warnings.append("profit factor unstable across windows")
    if pd.notna(exp_std) and exp_std > 300:
        warnings.append("expectancy dispersion high")
    if dd_max > 12:
        warnings.append("drawdown spike detected")

    overfit_risk = "unknown"
    if not train_rows.empty:
        train_pf = train_rows["profit_factor"].replace(float("inf"), pd.NA).dropna().mean()
        test_pf = test_rows["profit_factor"].replace(float("inf"), pd.NA).dropna().mean()
        train_exp = train_rows["expectancy"].mean()
        test_exp = test_rows["expectancy"].mean()
        if pd.notna(train_pf) and pd.notna(test_pf) and train_pf > test_pf * 1.75:
            warnings.append("in-sample profit factor materially exceeds out-of-sample")
            overfit_risk = "high"
        elif train_exp > test_exp * 1.75 and train_exp > 0:
            warnings.append("in-sample expectancy materially exceeds out-of-sample")
            overfit_risk = "high"
        else:
            overfit_risk = "moderate" if warnings else "low"

    if consistency_score >= 75 and not warnings:
        system_status = "Stable paper-trading candidate"
    elif consistency_score >= 60:
        system_status = "Paper-trading candidate"
    elif "too few trades across test windows" in warnings:
        system_status = "Requires more samples"
    else:
        system_status = "Unstable research only"

    return {
        "system_status": system_status,
        "overfit_risk": overfit_risk,
        "consistency_score": consistency_score,
        "test_pass_rate": round(pass_rate, 2),
        "positive_expectancy_rate": round(positive_expectancy_rate, 2),
        "enough_trades_rate": round(enough_trades_rate, 2),
        "profit_factor_std": 0.0 if pd.isna(pf_std) else round(float(pf_std), 4),
        "expectancy_std": 0.0 if pd.isna(exp_std) else round(float(exp_std), 4),
        "max_test_drawdown_percent": round(float(dd_max), 4),
        "warnings": "; ".join(warnings) if warnings else "none",
    }
