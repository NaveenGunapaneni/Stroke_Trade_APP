"""
Risk-based position sizing.
Calculates position size based on account risk and stop loss distance.
"""

from dataclasses import dataclass
import math


@dataclass
class PositionSize:
    """Position sizing result."""
    units: float
    risk_amount: float
    potential_loss: float
    potential_gain: float


class PositionSizer:
    """Calculates position size based on risk management rules."""
    
    def __init__(self, config):
        """
        Initialize position sizer.
        
        Args:
            config: RiskConfig object
        """
        self.config = config
    
    def calculate_position_size(
        self,
        account_balance: float,
        entry_price: float,
        stop_loss: float,
        take_profit: float,
    ) -> PositionSize:
        """
        Calculate position size based on fixed % risk per trade.
        
        Formula:
            Risk Amount = Account Balance * Risk %
            Stop Loss Distance = |Entry - SL|
            Position Size = Risk Amount / Stop Loss Distance
        
        Args:
            account_balance: Current account balance
            entry_price: Entry price
            stop_loss: Stop loss price
            take_profit: Take profit price
        
        Returns:
            PositionSize object with units and risk metrics
        """
        if not all(math.isfinite(value) for value in [account_balance, entry_price, stop_loss, take_profit]):
            return PositionSize(
                units=0,
                risk_amount=0,
                potential_loss=0,
                potential_gain=0,
            )
        
        # Calculate risk amount
        risk_amount = account_balance * self.config.risk_per_trade
        
        # Calculate stop loss distance
        sl_distance = abs(entry_price - stop_loss)
        
        if sl_distance <= 0:
            return PositionSize(
                units=0,
                risk_amount=0,
                potential_loss=0,
                potential_gain=0,
            )
        
        # Calculate position size
        units = risk_amount / sl_distance
        
        # Calculate potential gain/loss
        tp_distance = abs(take_profit - entry_price)
        potential_loss = units * sl_distance
        potential_gain = units * tp_distance
        
        return PositionSize(
            units=units,
            risk_amount=risk_amount,
            potential_loss=potential_loss,
            potential_gain=potential_gain,
        )
    
    def validate_position_size(
        self,
        position_size: PositionSize,
        max_position_units: float = 100.0,
    ) -> bool:
        """
        Validate position size against constraints.
        
        Args:
            position_size: PositionSize object
            max_position_units: Maximum allowed position size
        
        Returns:
            True if valid, False otherwise
        """
        if position_size.units <= 0:
            return False
        
        if position_size.units > max_position_units:
            return False
        
        return True
    
    def adjust_for_max_risk(
        self,
        position_size: PositionSize,
        max_risk_amount: float,
    ) -> PositionSize:
        """
        Adjust position size if risk exceeds maximum.
        
        Args:
            position_size: Original PositionSize
            max_risk_amount: Maximum allowed risk amount
        
        Returns:
            Adjusted PositionSize
        """
        if position_size.risk_amount > max_risk_amount:
            adjustment_factor = max_risk_amount / position_size.risk_amount
            
            return PositionSize(
                units=position_size.units * adjustment_factor,
                risk_amount=max_risk_amount,
                potential_loss=position_size.potential_loss * adjustment_factor,
                potential_gain=position_size.potential_gain * adjustment_factor,
            )
        
        return position_size
