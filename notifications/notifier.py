"""
Notification system for trade signals.
Abstract base class for different notification methods.
"""

from abc import ABC, abstractmethod
from strategy.signal_generator import TradeSignal


class Notifier(ABC):
    """Abstract base class for notifiers."""
    
    @abstractmethod
    def send_signal(self, signal: TradeSignal) -> bool:
        """
        Send trade signal to user.
        
        Args:
            signal: TradeSignal object
        
        Returns:
            True if sent successfully
        """
        pass
    
    @abstractmethod
    def send_message(self, message: str) -> bool:
        """
        Send generic message.
        
        Args:
            message: Message text
        
        Returns:
            True if sent successfully
        """
        pass
    
    @abstractmethod
    def get_user_response(self, timeout_seconds: int = 300) -> str:
        """
        Wait for user response (approve/reject/modify).
        
        Args:
            timeout_seconds: How long to wait for response
        
        Returns:
            User response: "APPROVE", "REJECT", or modified signal
        """
        pass
