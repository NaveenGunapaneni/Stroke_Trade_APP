"""
Confluence scoring and momentum analysis.
Combines multiple signals into a single confidence score.
"""

import pandas as pd
import numpy as np


def calculate_confluence_score(row: pd.Series, config) -> float:
    """
    Calculate confluence score (0-1) based on multiple factors.
    
    Factors:
    - Trend alignment (EMA crossover)
    - Momentum (RSI, MACD)
    - Structure (price near key levels)
    - Volatility (ATR for confirmation)
    
    Args:
        row: Single row from dataframe with all indicators
        config: StrategyConfig object
    
    Returns:
        Confluence score 0-1
    """
    score = 0.0
    weight_sum = 0.0
    
    # 1. Trend alignment (40% weight)
    if pd.notna(row.get("ema_fast")) and pd.notna(row.get("ema_slow")):
        if row["ema_fast"] > row["ema_slow"]:
            score += 0.4  # Uptrend
            weight_sum += 0.4
        elif row["ema_fast"] < row["ema_slow"]:
            score -= 0.4  # Downtrend
            weight_sum += 0.4
    
    # 2. Momentum - RSI (30% weight)
    if pd.notna(row.get("rsi")):
        rsi = row["rsi"]
        if 30 < rsi < 70:  # Neutral zone
            score += 0.15
            weight_sum += 0.3
        elif rsi > 70:  # Overbought
            score -= 0.15
            weight_sum += 0.3
        elif rsi < 30:  # Oversold
            score += 0.15
            weight_sum += 0.3
    
    # 3. MACD momentum (20% weight)
    if pd.notna(row.get("macd_hist")):
        if row["macd_hist"] > 0:
            score += 0.2
            weight_sum += 0.2
        else:
            score -= 0.2
            weight_sum += 0.2
    
    # 4. Trend slope (10% weight)
    if pd.notna(row.get("ema_slow_slope")):
        if row["ema_slow_slope"] > 0:
            score += 0.1
            weight_sum += 0.1
        else:
            score -= 0.1
            weight_sum += 0.1
    
    # Normalize to 0-1 range
    if weight_sum > 0:
        normalized_score = (score / weight_sum + 1) / 2  # Convert from [-1, 1] to [0, 1]
        return max(0.0, min(1.0, normalized_score))
    
    return 0.5  # Neutral if no data


def calculate_directional_confluence_score(
    row: pd.Series,
    config,
    direction: str,
) -> float:
    """
    Score confluence for the intended trade direction.
    A SELL in a clean downtrend should score high, not low.
    """
    if direction not in {"BUY", "SELL"}:
        return 0.0
    
    score = 0.0
    weight_sum = 0.0
    bullish = direction == "BUY"
    
    if pd.notna(row.get("ema_fast")) and pd.notna(row.get("ema_slow")):
        trend_ok = row["ema_fast"] > row["ema_slow"] if bullish else row["ema_fast"] < row["ema_slow"]
        score += 0.30 if trend_ok else 0.0
        weight_sum += 0.30
    
    if pd.notna(row.get("ema_slow_slope_atr")):
        slope_ok = row["ema_slow_slope_atr"] > 0 if bullish else row["ema_slow_slope_atr"] < 0
        score += 0.20 if slope_ok else 0.0
        weight_sum += 0.20
    
    if pd.notna(row.get("macd_hist")):
        macd_ok = row["macd_hist"] > 0 if bullish else row["macd_hist"] < 0
        score += 0.20 if macd_ok else 0.0
        weight_sum += 0.20
    
    if pd.notna(row.get("rsi")):
        rsi = row["rsi"]
        rsi_ok = 45 <= rsi <= 68 if bullish else 32 <= rsi <= 55
        score += 0.20 if rsi_ok else 0.0
        weight_sum += 0.20
    
    if pd.notna(row.get("trend_strength_atr")):
        strength_ok = row["trend_strength_atr"] >= config.min_trend_strength_atr
        score += 0.10 if strength_ok else 0.0
        weight_sum += 0.10
    
    return score / weight_sum if weight_sum else 0.0


def detect_structure_break(df: pd.DataFrame, lookback: int = 50) -> pd.Series:
    """
    Detect break of structure (BOS).
    
    BOS occurs when price breaks above recent high or below recent low.
    
    Args:
        df: OHLCV dataframe
        lookback: Number of bars to look back for structure
    
    Returns:
        Series with BOS signal: 1 (bullish BOS), -1 (bearish BOS), 0 (no BOS)
    """
    df = df.copy()
    
    recent_high = df["high"].rolling(window=lookback).max().shift(1)
    recent_low = df["low"].rolling(window=lookback).min().shift(1)
    
    bos = pd.Series(0, index=df.index)
    
    # Bullish BOS: close above recent high
    bos[df["close"] > recent_high] = 1
    
    # Bearish BOS: close below recent low
    bos[df["close"] < recent_low] = -1
    
    return bos


def detect_pullback(df: pd.DataFrame, lookback: int = 20) -> pd.Series:
    """
    Detect pullback to key levels.
    
    Pullback: Price retraces to EMA or key level after trending move.
    
    Args:
        df: OHLCV dataframe
        lookback: Number of bars for pullback detection
    
    Returns:
        Series with pullback signal: 1 (bullish pullback), -1 (bearish pullback), 0 (no pullback)
    """
    df = df.copy()
    
    pullback = pd.Series(0, index=df.index)
    
    # Bullish pullback: price touches EMA_slow from above
    if "ema_slow" in df.columns:
        bullish_pullback = (df["low"] <= df["ema_slow"]) & (df["close"] > df["ema_slow"])
        pullback[bullish_pullback] = 1
    
    # Bearish pullback: price touches EMA_slow from below
    if "ema_slow" in df.columns:
        bearish_pullback = (df["high"] >= df["ema_slow"]) & (df["close"] < df["ema_slow"])
        pullback[bearish_pullback] = -1
    
    return pullback


def add_structure_levels(df: pd.DataFrame, lookback: int = 50) -> pd.DataFrame:
    """
    Add key structure levels to dataframe.
    
    Args:
        df: OHLCV dataframe
        lookback: Number of bars for level detection
    
    Returns:
        DataFrame with structure levels
    """
    df = df.copy()
    
    df["recent_high"] = df["high"].rolling(window=lookback).max()
    df["recent_low"] = df["low"].rolling(window=lookback).min()
    df["bos_signal"] = detect_structure_break(df, lookback)
    df["pullback_signal"] = detect_pullback(df, lookback)
    
    return df
