"""
Order management system.
Tracks open orders, modifications, and closures.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class OrderStatus(Enum):
    """Order status enumeration."""
    PENDING = "PENDING"
    OPEN = "OPEN"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    CLOSED = "CLOSED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


@dataclass
class Order:
    """Represents a single order."""
    order_id: str
    symbol: str
    direction: str  # "BUY" or "SELL"
    entry_price: float
    stop_loss: float
    take_profit: float
    position_size: float
    status: OrderStatus = OrderStatus.PENDING
    entry_time: datetime = field(default_factory=datetime.now)
    exit_time: Optional[datetime] = None
    exit_price: Optional[float] = None
    pnl: float = 0.0
    pnl_percent: float = 0.0
    
    def __str__(self) -> str:
        """Pretty print order."""
        return f"""
Order #{self.order_id}
  Symbol: {self.symbol}
  Direction: {self.direction}
  Entry: {self.entry_price:.2f}
  SL: {self.stop_loss:.2f}
  TP: {self.take_profit:.2f}
  Size: {self.position_size:.2f}
  Status: {self.status.value}
  PnL: {self.pnl:.2f} ({self.pnl_percent:.2f}%)
"""


class OrderManager:
    """Manages order lifecycle."""
    
    def __init__(self):
        """Initialize order manager."""
        self.orders: List[Order] = []
        self.order_counter = 0
    
    def create_order(
        self,
        symbol: str,
        direction: str,
        entry_price: float,
        stop_loss: float,
        take_profit: float,
        position_size: float,
    ) -> Order:
        """
        Create a new order.
        
        Args:
            symbol: Trading symbol
            direction: "BUY" or "SELL"
            entry_price: Entry price
            stop_loss: Stop loss price
            take_profit: Take profit price
            position_size: Position size in units
        
        Returns:
            Order object
        """
        self.order_counter += 1
        order_id = f"ORD-{self.order_counter:06d}"
        
        order = Order(
            order_id=order_id,
            symbol=symbol,
            direction=direction,
            entry_price=entry_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            position_size=position_size,
        )
        
        self.orders.append(order)
        return order
    
    def update_order_status(self, order_id: str, status: OrderStatus) -> bool:
        """
        Update order status.
        
        Args:
            order_id: Order ID
            status: New status
        
        Returns:
            True if updated successfully
        """
        for order in self.orders:
            if order.order_id == order_id:
                order.status = status
                return True
        return False
    
    def close_order(
        self,
        order_id: str,
        exit_price: float,
        exit_reason: str = "TP",
    ) -> bool:
        """
        Close an order and calculate PnL.
        
        Args:
            order_id: Order ID
            exit_price: Exit price
            exit_reason: Reason for exit (TP, SL, Manual)
        
        Returns:
            True if closed successfully
        """
        for order in self.orders:
            if order.order_id == order_id:
                order.exit_price = exit_price
                order.exit_time = datetime.now()
                order.status = OrderStatus.CLOSED
                
                # Calculate PnL
                if order.direction == "BUY":
                    pnl = (exit_price - order.entry_price) * order.position_size
                else:  # SELL
                    pnl = (order.entry_price - exit_price) * order.position_size
                
                order.pnl = pnl
                order.pnl_percent = (pnl / (order.entry_price * order.position_size)) * 100
                
                return True
        
        return False
    
    def modify_order(
        self,
        order_id: str,
        new_stop_loss: Optional[float] = None,
        new_take_profit: Optional[float] = None,
    ) -> bool:
        """
        Modify an open order's SL/TP.
        
        Args:
            order_id: Order ID
            new_stop_loss: New stop loss price
            new_take_profit: New take profit price
        
        Returns:
            True if modified successfully
        """
        for order in self.orders:
            if order.order_id == order_id and order.status == OrderStatus.OPEN:
                if new_stop_loss is not None:
                    order.stop_loss = new_stop_loss
                if new_take_profit is not None:
                    order.take_profit = new_take_profit
                return True
        
        return False
    
    def get_open_orders(self) -> List[Order]:
        """Get all open orders."""
        return [o for o in self.orders if o.status == OrderStatus.OPEN]
    
    def get_order_by_id(self, order_id: str) -> Optional[Order]:
        """Get order by ID."""
        for order in self.orders:
            if order.order_id == order_id:
                return order
        return None
    
    def get_all_orders(self) -> List[Order]:
        """Get all orders."""
        return self.orders.copy()
