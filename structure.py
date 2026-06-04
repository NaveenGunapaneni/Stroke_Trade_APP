import pandas as pd
import numpy as np


def detect_trend(df: pd.DataFrame) -> pd.DataFrame:
    """
    Simple trend classification:
    - up: ema_20 > ema_50 and ema_50 rising
    - down: ema_20 < ema_50 and ema_50 falling
    - neutral: otherwise
    """
    df = df.copy()
    ema20 = df["ema_20"]
    ema50 = df["ema_50"]
    ema50_slope = ema50.diff()

    conditions = [
        (ema20 > ema50) & (ema50_slope > 0),
        (ema20 < ema50) & (ema50_slope < 0),
    ]
    choices = ["up", "down"]
    df["trend"] = np.select(conditions, choices, default="neutral")
    return df


def add_key_levels(df: pd.DataFrame, lookback: int = 50) -> pd.DataFrame:
    """
    Add recent high/low over rolling window.
    """
    df = df.copy()
    df["recent_high"] = df["high"].rolling(window=lookback).max()
    df["recent_low"] = df["low"].rolling(window=lookback).min()
    return df