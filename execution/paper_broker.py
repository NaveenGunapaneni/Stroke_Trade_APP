"""
Paper trading broker implementation.
Simulates order execution for backtesting and paper trading.
"""

from execution.order_manager import Order, OrderStatus, OrderManager
from typing import Optional
from datetime import datetime


class PaperBroker:
    """Paper trading broker - simulates order execution."""
    
    def __init__(self, initial_balance: float = 10000.0):
        """
        Initialize paper broker.
        
        Args:
            initial_balance: Starting account balance
        """
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.order_manager = OrderManager()
    
    def place_order(
        self,
        symbol: str,
        direction: str,
        entry_price: float,
        stop_loss: float,
        take_profit: float,
        position_size: float,
    ) -> Order:
        """
        Place a new order (immediately filled in paper trading).
        
        Args:
            symbol: Trading symbol
            direction: "BUY" or "SELL"
            entry_price: Entry price
            stop_loss: Stop loss price
            take_profit: Take profit price
            position_size: Position size
        
        Returns:
            Order object
        """
        order = self.order_manager.create_order(
            symbol=symbol,
            direction=direction,
            entry_price=entry_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            position_size=position_size,
        )
        
        # Immediately fill the order in paper trading
        order.status = OrderStatus.OPEN
        
        # Deduct margin from balance (simplified)
        margin_required = entry_price * position_size * 0.1  # 10% margin
        self.balance -= margin_required
        
        return order
    
    def close_order(
        self,
        order_id: str,
        exit_price: float,
        exit_reason: str = "MANUAL",
    ) -> bool:
        """
        Close an order.
        
        Args:
            order_id: Order ID
            exit_price: Exit price
            exit_reason: Reason for exit
        
        Returns:
            True if closed successfully
        """
        order = self.order_manager.get_order_by_id(order_id)
        if not order:
            return False
        
        # Calculate PnL
        if order.direction == "BUY":
            pnl = (exit_price - order.entry_price) * order.position_size
        else:  # SELL
            pnl = (order.entry_price - exit_price) * order.position_size
        
        # Update balance
        margin_required = order.entry_price * order.position_size * 0.1
        self.balance += margin_required + pnl
        
        # Close order
        self.order_manager.close_order(order_id, exit_price, exit_reason)
        
        return True
    
    def check_stop_loss(self, order_id: str, current_price: float) -> bool:
        """
        Check if stop loss is hit.
        
        Args:
            order_id: Order ID
            current_price: Current market price
        
        Returns:
            True if SL is hit
        """
        order = self.order_manager.get_order_by_id(order_id)
        if not order or order.status != OrderStatus.OPEN:
            return False
        
        if order.direction == "BUY":
            return current_price <= order.stop_loss
        else:  # SELL
            return current_price >= order.stop_loss
    
    def check_take_profit(self, order_id: str, current_price: float) -> bool:
        """
        Check if take profit is hit.
        
        Args:
            order_id: Order ID
            current_price: Current market price
        
        Returns:
            True if TP is hit
        """
        order = self.order_manager.get_order_by_id(order_id)
        if not order or order.status != OrderStatus.OPEN:
            return False
        
        if order.direction == "BUY":
            return current_price >= order.take_profit
        else:  # SELL
            return current_price <= order.take_profit
    
    def get_balance(self) -> float:
        """Get current account balance."""
        return self.balance
    
    def get_equity(self) -> float:
        """
        Get current equity (balance + unrealized PnL).
        
        Returns:
            Current equity
        """
        unrealized_pnl = 0.0
        
        for order in self.order_manager.get_open_orders():
            if order.direction == "BUY":
                unrealized_pnl += (order.entry_price - order.entry_price) * order.position_size
            else:
                unrealized_pnl += (order.entry_price - order.entry_price) * order.position_size
        
        return self.balance + unrealized_pnl
    
    def get_open_orders(self):
        """Get all open orders."""
        return self.order_manager.get_open_orders()
    
    def get_all_orders(self):
        """Get all orders."""
        return self.order_manager.get_all_orders()
