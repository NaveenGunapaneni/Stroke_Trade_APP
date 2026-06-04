"""
Enhanced technical indicators for trading signals.
"""

import pandas as pd
import numpy as np


def ema(series: pd.Series, period: int) -> pd.Series:
    """Exponential Moving Average."""
    return series.ewm(span=period, adjust=False).mean()


def sma(series: pd.Series, period: int) -> pd.Series:
    """Simple Moving Average."""
    return series.rolling(window=period).mean()


def atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """
    Average True Range - measures volatility.
    Used for dynamic stop loss and take profit sizing.
    """
    high = df["high"]
    low = df["low"]
    close = df["close"]
    
    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr_val = tr.rolling(window=period).mean()
    return atr_val


def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    """Relative Strength Index - momentum oscillator."""
    delta = series.diff()
    gain = (delta.where(delta > 0, 0.0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0.0)).rolling(window=period).mean()
    rs = gain / loss.replace(0, np.nan)
    rsi_val = 100 - (100 / (1 + rs))
    return rsi_val


def macd(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> tuple:
    """
    MACD - Moving Average Convergence Divergence.
    Returns: (macd_line, signal_line, histogram)
    """
    ema_fast = ema(series, fast)
    ema_slow = ema(series, slow)
    macd_line = ema_fast - ema_slow
    signal_line = ema(macd_line, signal)
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram


def add_all_indicators(df: pd.DataFrame, config) -> pd.DataFrame:
    """
    Add all technical indicators to dataframe.
    
    Args:
        df: OHLCV dataframe
        config: StrategyConfig object
    
    Returns:
        DataFrame with all indicators
    """
    df = df.copy()
    close = df["close"]
    
    # Trend indicators
    df["ema_fast"] = ema(close, config.ema_fast)
    df["ema_slow"] = ema(close, config.ema_slow)
    
    # Volatility
    df["atr"] = atr(df, config.atr_period)
    df["atr_percentile"] = df["atr"].rolling(window=100, min_periods=50).rank(pct=True)
    
    # Momentum
    df["rsi"] = rsi(close, config.rsi_period)
    df["macd"], df["macd_signal"], df["macd_hist"] = macd(close)
    
    # Trend slope (rate of change)
    df["ema_slow_slope"] = df["ema_slow"].diff()
    df["trend_strength_atr"] = (df["ema_fast"] - df["ema_slow"]).abs() / df["atr"]
    df["ema_slow_slope_atr"] = df["ema_slow_slope"] / df["atr"]
    
    return df
