"""
Enhanced data fetching module.
Supports multiple data sources and timeframes.
"""

import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional


def _cache_path(symbol: str, interval: str, period: str) -> Path:
    safe_symbol = symbol.replace("=", "_").replace("/", "_")
    return Path("data_cache") / f"{safe_symbol}_{interval}_{period}.csv"


def fetch_gold_data(
    symbol: str = "GC=F",
    interval: str = "15m",
    period: str = "7d",
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> pd.DataFrame:
    """
    Fetch OHLCV data for gold futures.
    
    Args:
        symbol: Ticker symbol (default: GC=F for gold futures)
        interval: Timeframe (1m, 5m, 15m, 1h, 1d, etc.)
        period: Period to fetch (1d, 5d, 1mo, 3mo, 6mo, 1y, etc.)
        start_date: Start date (YYYY-MM-DD) - overrides period
        end_date: End date (YYYY-MM-DD)
    
    Returns:
        DataFrame with OHLCV data
    """
    cache_file = _cache_path(symbol, interval, period)
    
    try:
        if start_date and end_date:
            df = yf.download(
                tickers=symbol,
                start=start_date,
                end=end_date,
                interval=interval,
                auto_adjust=False,
                progress=False,
            )
        else:
            df = yf.download(
                tickers=symbol,
                period=period,
                interval=interval,
                auto_adjust=False,
                progress=False,
            )
        
        if df.empty:
            raise ValueError("No data returned from remote provider")
        
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.droplevel(
                1 if df.columns.names[1] == "Ticker" else 0
            )

        # Standardize column names
        df = df.rename(columns=str.lower)
        df.index.name = "timestamp"
        
        # Ensure required columns exist
        required_cols = ["open", "high", "low", "close", "volume"]
        if not all(col in df.columns for col in required_cols):
            raise ValueError(f"Missing required columns. Got: {df.columns.tolist()}")
        
        # Remove any NaN rows
        df = df.dropna()
        
        if not start_date and not end_date and not df.empty:
            cache_file.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(cache_file)
        
        return df
    
    except Exception as e:
        print(f"Error fetching data: {e}")
    
    if cache_file.exists():
        try:
            cached = pd.read_csv(cache_file, index_col="timestamp", parse_dates=True)
            print(f"Using cached data: {cache_file}")
            return cached
        except Exception as cache_error:
            print(f"Error reading cached data: {cache_error}")
    
    return pd.DataFrame()


def fetch_multiple_timeframes(
    symbol: str = "GC=F",
    timeframes: list = None,
    period: str = "7d",
) -> dict:
    """
    Fetch data for multiple timeframes (for higher TF confirmation).
    
    Args:
        symbol: Ticker symbol
        timeframes: List of timeframes (e.g., ["15m", "1h", "4h"])
        period: Period to fetch
    
    Returns:
        Dictionary with {timeframe: dataframe}
    """
    if timeframes is None:
        timeframes = ["15m", "1h", "4h"]
    
    data = {}
    for tf in timeframes:
        df = fetch_gold_data(symbol=symbol, interval=tf, period=period)
        if not df.empty:
            data[tf] = df
    
    return data


def resample_data(df: pd.DataFrame, target_interval: str) -> pd.DataFrame:
    """
    Resample OHLCV data to a different timeframe.
    
    Args:
        df: Original OHLCV dataframe
        target_interval: Target timeframe (e.g., "1h", "4h", "1d")
    
    Returns:
        Resampled dataframe
    """
    agg_dict = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "volume": "sum",
    }
    
    resampled = df.resample(target_interval).agg(agg_dict)
    return resampled.dropna()


def add_data_quality_checks(df: pd.DataFrame) -> dict:
    """
    Check data quality and return metrics.
    
    Args:
        df: OHLCV dataframe
    
    Returns:
        Dictionary with quality metrics
    """
    checks = {
        "total_bars": len(df),
        "missing_values": df.isnull().sum().sum(),
        "date_range": f"{df.index[0]} to {df.index[-1]}",
        "gaps": detect_data_gaps(df),
    }
    return checks


def detect_data_gaps(df: pd.DataFrame, max_gap_minutes: int = 60) -> int:
    """
    Detect gaps in time series data.
    
    Args:
        df: OHLCV dataframe
        max_gap_minutes: Maximum allowed gap in minutes
    
    Returns:
        Number of gaps detected
    """
    if len(df) < 2:
        return 0
    
    time_diffs = df.index.to_series().diff()
    gaps = (time_diffs > pd.Timedelta(minutes=max_gap_minutes)).sum()
    return gaps
