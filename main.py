"""
Main entry point for the trading system.
Demonstrates complete workflow: signal generation → approval → execution.
"""

from trading_system import TradingSystem
from config import STRATEGY_CONFIG, RISK_CONFIG, EXECUTION_CONFIG, NOTIFICATION_CONFIG


def main():
    """Run the trading system."""
    
    print("\n" + "="*60)
    print("🚀 XAUUSD SEMI-AUTOMATED TRADING SYSTEM")
    print("="*60)
    print("Human-in-the-Loop Trading with Risk Management")
    print("="*60 + "\n")
    
    # Initialize trading system
    system = TradingSystem(
        strategy_config=STRATEGY_CONFIG,
        risk_config=RISK_CONFIG,
        execution_config=EXECUTION_CONFIG,
        notification_config=NOTIFICATION_CONFIG,
    )
    
    # Print configuration
    print("📋 Configuration:")
    print(f"  Symbol:              {EXECUTION_CONFIG.symbol}")
    print(f"  Timeframe:           {EXECUTION_CONFIG.timeframe}")
    print(f"  Initial Balance:     ${EXECUTION_CONFIG.account_balance:,.2f}")
    print(f"  Risk per Trade:      {RISK_CONFIG.risk_per_trade*100:.1f}%")
    print(f"  Max Trades/Day:      {RISK_CONFIG.max_trades_per_day}")
    print(f"  Max Drawdown:        {RISK_CONFIG.max_drawdown_percent:.1f}%")
    print(f"  Min Confluence:      {STRATEGY_CONFIG.min_confluence_score:.1%}")
    print()
    
    # Run trading system
    system.is_running = True
    cycle = 0
    
    while system.is_running:
        cycle += 1
        print(f"\n{'='*60}")
        print(f"CYCLE #{cycle}")
        print(f"{'='*60}")
        
        try:
            system.run_once()
        except KeyboardInterrupt:
            print("\n\n👋 System interrupted by user")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
            break
        
        # Ask if user wants to continue
        print("\n" + "-"*60)
        try:
            cont = input("Continue to next cycle? (y/n): ").strip().lower()
            if cont != "y":
                print("👋 Exiting...")
                break
        except KeyboardInterrupt:
            print("\n👋 System interrupted")
            break
    
    # Print final summary
    print("\n" + "="*60)
    print("FINAL SUMMARY")
    print("="*60)
    system.print_status()
    
    summary = system.logger.get_trades_summary()
    if summary:
        print("\n📊 Trading Statistics:")
        print(f"  Total Trades:      {summary.get('total_trades', 0)}")
        print(f"  Winning Trades:    {summary.get('winning_trades', 0)}")
        print(f"  Losing Trades:     {summary.get('losing_trades', 0)}")
        print(f"  Win Rate:          {summary.get('win_rate', 0):.1f}%")
        print(f"  Profit Factor:     {summary.get('profit_factor', 0):.2f}")
        print(f"  Total PnL:         ${summary.get('total_pnl', 0):,.2f}")
        print(f"  Avg Win:           ${summary.get('avg_win', 0):,.2f}")
        print(f"  Avg Loss:          ${summary.get('avg_loss', 0):,.2f}")
    
    print("\n✓ Logs saved to: logs/")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
