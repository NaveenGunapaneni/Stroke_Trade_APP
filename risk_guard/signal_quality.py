"""Explainable signal quality scoring."""

from dataclasses import dataclass

import pandas as pd


@dataclass
class SignalQualityScorer:
    """Scores strategy signals from 0 to 100."""

    config: object

    def score(self, signal, df: pd.DataFrame) -> tuple:
        """Return score, label, and scoring reasons."""
        latest = df.iloc[-1]
        direction = signal.direction
        bullish = direction == "BUY"

        components = []

        trend_ok = (
            latest["ema_fast"] > latest["ema_slow"]
            if bullish
            else latest["ema_fast"] < latest["ema_slow"]
        )
        components.append(("trend alignment", 25, trend_ok))

        slope_ok = (
            latest["ema_slow_slope_atr"] > 0
            if bullish
            else latest["ema_slow_slope_atr"] < 0
        )
        components.append(("HTF confirmation proxy", 15, slope_ok))

        momentum_ok = (
            latest["macd_hist"] > 0 and 45 <= latest["rsi"] <= 68
            if bullish
            else latest["macd_hist"] < 0 and 32 <= latest["rsi"] <= 55
        )
        components.append(("momentum", 20, momentum_ok))

        structure_ok = (
            (bullish and "Bullish" in signal.structure_level)
            or ((not bullish) and "Bearish" in signal.structure_level)
        )
        components.append(("structure quality", 25, structure_ok))

        atr_pct = latest.get("atr_percentile")
        volatility_ok = (
            pd.notna(atr_pct)
            and self.config.low_volatility_atr_percentile < atr_pct < self.config.high_volatility_atr_percentile
        )
        components.append(("volatility quality", 15, volatility_ok))

        score = sum(weight for _, weight, ok in components if ok)
        reasons = [
            f"{name}: {'pass' if ok else 'fail'} ({weight})"
            for name, weight, ok in components
        ]

        if score < self.config.weak_signal_quality:
            label = "reject"
        elif score < self.config.min_signal_quality:
            label = "weak"
        else:
            label = "high_quality"

        return score, label, reasons
