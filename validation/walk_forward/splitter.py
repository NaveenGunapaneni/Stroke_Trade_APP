"""Chronological walk-forward window splitting."""

from dataclasses import dataclass
from typing import List

import pandas as pd


@dataclass
class WalkForwardWindow:
    """One train/test walk-forward window."""

    window_id: int
    train_start: pd.Timestamp
    train_end: pd.Timestamp
    test_start: pd.Timestamp
    test_end: pd.Timestamp
    train_df: pd.DataFrame
    test_df: pd.DataFrame


def split_walk_forward(
    df: pd.DataFrame,
    train_days: int = 180,
    test_days: int = 30,
    step_days: int = 30,
    allow_partial_test: bool = False,
) -> List[WalkForwardWindow]:
    """Split data into rolling chronological train/test windows."""
    if df.empty:
        return []

    data = df.sort_index()
    start = pd.Timestamp(data.index[0])
    end = pd.Timestamp(data.index[-1])
    windows = []
    window_id = 1
    cursor = start

    while True:
        train_start = cursor
        train_end = train_start + pd.Timedelta(days=train_days)
        test_start = train_end
        test_end = test_start + pd.Timedelta(days=test_days)

        if test_start >= end:
            break
        if not allow_partial_test and test_end > end:
            break

        train_df = data[(data.index >= train_start) & (data.index < train_end)].copy()
        test_df = data[(data.index >= test_start) & (data.index < test_end)].copy()

        if not train_df.empty and not test_df.empty:
            windows.append(
                WalkForwardWindow(
                    window_id=window_id,
                    train_start=train_df.index[0],
                    train_end=train_df.index[-1],
                    test_start=test_df.index[0],
                    test_end=test_df.index[-1],
                    train_df=train_df,
                    test_df=test_df,
                )
            )
            window_id += 1

        cursor = cursor + pd.Timedelta(days=step_days)

    return windows
