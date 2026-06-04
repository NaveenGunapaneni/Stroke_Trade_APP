import yfinance as yf
import pandas as pd


def fetch_gold_15m(period: str = "7d") -> pd.DataFrame:
    """
    Fetch recent 15-minute Gold futures data (GC=F) from Yahoo Finance.
    """
    df = yf.download(
        tickers="GC=F",
        period=period,
        interval="15m",
        auto_adjust=False,
        progress=False,
    )
    df = df.rename(columns=str.lower)
    df.index.name = "timestamp"
    return df