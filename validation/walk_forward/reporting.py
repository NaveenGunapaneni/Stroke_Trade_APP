"""Report writers for walk-forward validation."""

from pathlib import Path
from typing import Dict

import pandas as pd


def write_reports(
    output_dir: Path,
    window_rows: pd.DataFrame,
    regime_rows: pd.DataFrame,
    equity_rows: pd.DataFrame,
    stability: Dict,
) -> Dict[str, Path]:
    """Write all walk-forward output artifacts."""
    output_dir.mkdir(parents=True, exist_ok=True)

    report_path = output_dir / "WALK_FORWARD_REPORT.csv"
    regime_path = output_dir / "WALK_FORWARD_REGIME_REPORT.csv"
    equity_path = output_dir / "WALK_FORWARD_EQUITY.csv"
    status_path = output_dir / "SYSTEM_EVALUATION.csv"

    window_rows.to_csv(report_path, index=False)
    regime_rows.to_csv(regime_path, index=False)
    equity_rows.to_csv(equity_path, index=False)
    pd.DataFrame([stability]).to_csv(status_path, index=False)

    return {
        "report": report_path,
        "regime_report": regime_path,
        "equity": equity_path,
        "system_evaluation": status_path,
    }
