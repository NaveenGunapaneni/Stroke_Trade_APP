"""
Trade signal generation with reasoning and confluence analysis.
Generates signals ready for human approval.
"""

import pandas as pd
from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class TradeSignal:
    """Represents a complete trade signal with all details."""
    
    timestamp: datetime
    direction: str  # "BUY" or "SELL"
    entry_price: float
    stop_loss: float
    take_profit: float
    position_size: float
    risk_reward_ratio: float
    confluence_score: float
    reasoning: str
    
    # Additional context
    current_trend: str
    structure_level: str
    momentum_signal: str
    
    def __str__(self) -> str:
        """Pretty print the signal."""
        return f"""
╔════════════════════════════════════════════════════════════╗
║                    TRADE SIGNAL ALERT                      ║
╠════════════════════════════════════════════════════════════╣
║ Direction:        {self.direction:40} ║
║ Entry Price:      {self.entry_price:40.2f} ║
║ Stop Loss:        {self.stop_loss:40.2f} ║
║ Take Profit:      {self.take_profit:40.2f} ║
║ Position Size:    {self.position_size:40.2f} ║
║ Risk/Reward:      {self.risk_reward_ratio:40.2f} ║
║ Confidence:       {self.confluence_score:40.1%} ║
╠════════════════════════════════════════════════════════════╣
║ Trend:            {self.current_trend:40} ║
║ Structure:        {self.structure_level:40} ║
║ Momentum:         {self.momentum_signal:40} ║
╠════════════════════════════════════════════════════════════╣
║ Reasoning:                                                 ║
║ {self.reasoning:56} ║
╚════════════════════════════════════════════════════════════╝
"""


class SignalGenerator:
    """Generates trade signals based on strategy rules."""
    
    def __init__(self, config):
        """
        Initialize signal generator.
        
        Args:
            config: StrategyConfig object
        """
        self.config = config
    
    def generate_signal(
        self,
        df: pd.DataFrame,
        position_size: float,
        risk_reward_ratio: float = 2.0,
    ) -> Optional[TradeSignal]:
        """
        Generate a trade signal from current market data.
        
        Args:
            df: OHLCV dataframe with all indicators
            position_size: Position size in units
            risk_reward_ratio: Desired risk/reward ratio (e.g., 1:2)
        
        Returns:
            TradeSignal object or None if no signal
        """
        if df.empty or len(df) < 2:
            return None
        
        latest = df.iloc[-1]
        
        # Check if we have all required indicators
        required_cols = [
            "close", "ema_fast", "ema_slow", "atr", "rsi",
            "recent_high", "recent_low", "bos_signal", "pullback_signal",
            "atr_percentile", "trend_strength_atr", "ema_slow_slope_atr",
            "macd_hist",
        ]
        if not all(col in df.columns for col in required_cols):
            return None
        
        if latest[required_cols].isna().any():
            return None
        
        if not self._is_tradeable_session(df.index[-1]):
            return None
        
        # Determine signal direction and entry logic
        signal = self._evaluate_entry_conditions(df, latest)
        
        if signal is None:
            return None
        
        # Calculate stop loss and take profit
        direction, entry_price, structure_level = signal

        from indicators.momentum import calculate_directional_confluence_score
        confluence = calculate_directional_confluence_score(latest, self.config, direction)
        
        if confluence < self.config.min_confluence_score:
            return None
        
        if not self._is_market_regime_tradeable(latest):
            return None
        
        sl, tp = self._calculate_sl_tp(
            direction=direction,
            entry_price=entry_price,
            atr=latest["atr"],
            risk_reward_ratio=risk_reward_ratio,
        )
        
        # Build reasoning
        reasoning = self._build_reasoning(
            direction=direction,
            trend=self._get_trend(latest),
            structure=structure_level,
            confluence=confluence,
            rsi=latest["rsi"],
        )
        
        # Create signal object
        trade_signal = TradeSignal(
            timestamp=df.index[-1],
            direction=direction,
            entry_price=entry_price,
            stop_loss=sl,
            take_profit=tp,
            position_size=position_size,
            risk_reward_ratio=risk_reward_ratio,
            confluence_score=confluence,
            reasoning=reasoning,
            current_trend=self._get_trend(latest),
            structure_level=structure_level,
            momentum_signal=self._get_momentum_signal(latest),
        )
        
        return trade_signal
    
    def _evaluate_entry_conditions(
        self,
        df: pd.DataFrame,
        latest: pd.Series,
    ) -> Optional[tuple]:
        """
        Evaluate entry conditions: BOS, pullback, or confluence.
        
        Returns:
            Tuple of (direction, entry_price, structure_level) or None
        """
        current_price = latest["close"]
        
        trend = self._get_trend(latest)
        
        # Check for Break of Structure (BOS), only with the active trend.
        if latest["bos_signal"] == 1 and trend == "UP":
            return ("BUY", current_price, "Bullish BOS")
        elif latest["bos_signal"] == -1 and trend == "DOWN":
            return ("SELL", current_price, "Bearish BOS")
        
        # Check for pullback entry, only with the active trend.
        if latest["pullback_signal"] == 1 and trend == "UP":
            return ("BUY", current_price, "Bullish Pullback")
        elif latest["pullback_signal"] == -1 and trend == "DOWN":
            return ("SELL", current_price, "Bearish Pullback")
        
        return None
    
    def _is_tradeable_session(self, timestamp) -> bool:
        """Trade only during the core London/NY liquidity window."""
        hour = getattr(timestamp, "hour", None)
        if hour is None:
            return True
        if hour in self.config.blocked_session_hours_utc:
            return False
        return self.config.session_start_utc <= hour < self.config.session_end_utc
    
    def _is_market_regime_tradeable(self, row: pd.Series) -> bool:
        """Reject dead, chaotic, or weak-trend regimes."""
        atr_pct = row.get("atr_percentile")
        trend_strength = row.get("trend_strength_atr")
        
        if pd.isna(atr_pct) or pd.isna(trend_strength):
            return False
        
        if atr_pct < self.config.min_atr_percentile:
            return False
        
        if atr_pct > self.config.max_atr_percentile:
            return False
        
        return trend_strength >= self.config.min_trend_strength_atr
    
    def _calculate_sl_tp(
        self,
        direction: str,
        entry_price: float,
        atr: float,
        risk_reward_ratio: float = 2.0,
    ) -> tuple:
        """
        Calculate stop loss and take profit based on ATR.
        
        Args:
            direction: "BUY" or "SELL"
            entry_price: Entry price
            atr: Average True Range
            risk_reward_ratio: Desired RR ratio
        
        Returns:
            Tuple of (stop_loss, take_profit)
        """
        sl_distance = atr * self.config.atr_multiplier_sl
        tp_distance = atr * self.config.atr_multiplier_tp
        
        if direction == "BUY":
            sl = entry_price - sl_distance
            tp = entry_price + (sl_distance * risk_reward_ratio)
        else:  # SELL
            sl = entry_price + sl_distance
            tp = entry_price - (sl_distance * risk_reward_ratio)
        
        return sl, tp
    
    def _get_trend(self, row: pd.Series) -> str:
        """Determine current trend."""
        if pd.isna(row.get("ema_fast")) or pd.isna(row.get("ema_slow")):
            return "UNKNOWN"
        
        if row["ema_fast"] > row["ema_slow"]:
            return "UP"
        elif row["ema_fast"] < row["ema_slow"]:
            return "DOWN"
        else:
            return "NEUTRAL"
    
    def _get_momentum_signal(self, row: pd.Series) -> str:
        """Determine momentum signal."""
        if pd.isna(row.get("rsi")):
            return "UNKNOWN"
        
        rsi = row["rsi"]
        if rsi > 70:
            return "Overbought"
        elif rsi < 30:
            return "Oversold"
        elif rsi > 50:
            return "Bullish"
        else:
            return "Bearish"
    
    def _build_reasoning(
        self,
        direction: str,
        trend: str,
        structure: str,
        confluence: float,
        rsi: float,
    ) -> str:
        """Build human-readable reasoning for the signal."""
        reasons = []
        
        reasons.append(f"Direction: {direction}")
        reasons.append(f"Trend: {trend}")
        reasons.append(f"Structure: {structure}")
        reasons.append(f"Confluence Score: {confluence:.1%}")
        
        if not pd.isna(rsi):
            if rsi > 70:
                reasons.append("⚠️  RSI Overbought - Consider smaller position")
            elif rsi < 30:
                reasons.append("✓ RSI Oversold - Good entry opportunity")
            else:
                reasons.append(f"RSI: {rsi:.0f} (Neutral)")
        
        return " | ".join(reasons)
