"""
CLI-based notification system.
Displays signals in terminal and waits for user input.
"""

from notifications.notifier import Notifier
from strategy.signal_generator import TradeSignal
import sys


class CLINotifier(Notifier):
    """CLI-based notifier for terminal interaction."""
    
    def send_signal(self, signal: TradeSignal) -> bool:
        """
        Display trade signal in terminal.
        
        Args:
            signal: TradeSignal object
        
        Returns:
            True (always succeeds for CLI)
        """
        print(signal)
        return True
    
    def send_message(self, message: str) -> bool:
        """
        Display message in terminal.
        
        Args:
            message: Message text
        
        Returns:
            True (always succeeds for CLI)
        """
        print(f"\n📢 {message}\n")
        return True
    
    def get_user_response(self, timeout_seconds: int = 300) -> str:
        """
        Wait for user input in terminal.
        
        Options:
        - 'a' or 'approve': Approve the signal
        - 'r' or 'reject': Reject the signal
        - 'm' or 'modify': Modify SL/TP
        
        Args:
            timeout_seconds: Timeout (not enforced in CLI)
        
        Returns:
            User response
        """
        print("\n" + "="*60)
        print("AWAITING YOUR DECISION")
        print("="*60)
        print("Options:")
        print("  [A]pprove  - Execute the trade")
        print("  [R]eject   - Skip this signal")
        print("  [M]odify   - Edit SL/TP before executing")
        print("  [Q]uit     - Exit the system")
        print("="*60)
        
        while True:
            try:
                response = input("\nYour choice (A/R/M/Q): ").strip().upper()
                
                if response in ["A", "APPROVE"]:
                    return "APPROVE"
                elif response in ["R", "REJECT"]:
                    return "REJECT"
                elif response in ["M", "MODIFY"]:
                    return "MODIFY"
                elif response in ["Q", "QUIT"]:
                    return "QUIT"
                else:
                    print("Invalid input. Please enter A, R, M, or Q.")
            
            except KeyboardInterrupt:
                print("\n\nSystem interrupted by user.")
                return "QUIT"
            except Exception as e:
                print(f"Error reading input: {e}")
                return "REJECT"
    
    def get_modified_signal(self, signal: TradeSignal) -> TradeSignal:
        """
        Allow user to modify SL/TP.
        
        Args:
            signal: Original TradeSignal
        
        Returns:
            Modified TradeSignal
        """
        print("\n" + "="*60)
        print("MODIFY SIGNAL")
        print("="*60)
        print(f"Current Stop Loss:  {signal.stop_loss:.2f}")
        print(f"Current Take Profit: {signal.take_profit:.2f}")
        print("="*60)
        
        try:
            new_sl = input(f"New Stop Loss [{signal.stop_loss:.2f}]: ").strip()
            if new_sl:
                signal.stop_loss = float(new_sl)
            
            new_tp = input(f"New Take Profit [{signal.take_profit:.2f}]: ").strip()
            if new_tp:
                signal.take_profit = float(new_tp)
            
            print("\n✓ Signal modified successfully")
            return signal
        
        except ValueError:
            print("Invalid input. Using original values.")
            return signal
