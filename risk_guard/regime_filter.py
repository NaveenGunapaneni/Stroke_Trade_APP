"""Market regime classification and filtering."""

from dataclasses import dataclass

import pandas as pd


@dataclass
class MarketRegime:
    """Current market regime snapshot."""

    name: str
    reasons: list
    atr_percentile: float
    trend_strength_atr: float
    compression_atr: float


@dataclass
class RegimeFilter:
    """Classifies market state using ATR, EMA slope, and compression."""

    config: object

    def classify(self, df: pd.DataFrame) -> MarketRegime:
        """Classify the latest market regime."""
        latest = df.iloc[-1]
        atr_pct = float(latest.get("atr_percentile", 0.0))
        trend_strength = float(latest.get("trend_strength_atr", 0.0))
        atr = float(latest.get("atr", 0.0))

        lookback = min(self.config.compression_lookback, len(df))
        recent = df.tail(lookback)
        price_range = float(recent["high"].max() - recent["low"].min())
        compression_atr = price_range / atr if atr > 0 else 0.0

        reasons = [
            f"atr_percentile={atr_pct:.2f}",
            f"trend_strength_atr={trend_strength:.2f}",
            f"compression_atr={compression_atr:.2f}",
        ]

        if atr_pct >= self.config.high_volatility_atr_percentile:
            return MarketRegime("high_volatility", reasons, atr_pct, trend_strength, compression_atr)

        if atr_pct <= self.config.low_volatility_atr_percentile:
            return MarketRegime("low_volatility", reasons, atr_pct, trend_strength, compression_atr)

        if (
            trend_strength >= self.config.min_regime_trend_strength_atr
            and compression_atr > self.config.max_compression_atr
        ):
            return MarketRegime("trending", reasons, atr_pct, trend_strength, compression_atr)

        return MarketRegime("ranging", reasons, atr_pct, trend_strength, compression_atr)

    def evaluate(self, df: pd.DataFrame) -> tuple:
        """Return allowed flag, reasons, and regime."""
        regime = self.classify(df)
        if regime.name not in self.config.allowed_regimes:
            return False, [f"market regime rejected: {regime.name}"] + regime.reasons, regime
        return True, [f"market regime accepted: {regime.name}"] + regime.reasons, regime
