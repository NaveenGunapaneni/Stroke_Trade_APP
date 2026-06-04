"""
Backtesting script.
Run strategy on historical data to validate performance.
"""

from config import STRATEGY_CONFIG, RISK_CONFIG, RISK_GUARD_CONFIG, EXECUTION_CONFIG
from data import fetch_gold_data
from backtesting import BacktestEngine
from dataclasses import dataclass


@dataclass
class BacktestConfig:
    """Configuration for backtesting."""
    strategy: object
    risk: object
    risk_guard: object
    execution: object


def main():
    """Run backtest."""
    
    print("\n" + "="*60)
    print("🔄 XAUUSD STRATEGY BACKTEST")
    print("="*60 + "\n")
    
    # Create backtest config
    config = BacktestConfig(
        strategy=STRATEGY_CONFIG,
        risk=RISK_CONFIG,
        risk_guard=RISK_GUARD_CONFIG,
        execution=EXECUTION_CONFIG,
    )
    
    # Fetch historical data
    print("📊 Fetching historical data...")
    df = fetch_gold_data(
        symbol="GC=F",
        interval="15m",
        period="60d",
    )
    
    if df.empty:
        print("❌ Failed to fetch data")
        return
    
    print(f"✓ Fetched {len(df)} bars from {df.index[0]} to {df.index[-1]}")
    
    # Run backtest
    engine = BacktestEngine(config)
    results = engine.run(df, auto_approve=True)
    
    # Print results
    engine.print_results(results)
    
    # Print recommendations
    print("\n📋 RECOMMENDATIONS:")
    print("-" * 60)
    
    if results.get("total_trades", 0) == 0:
        print("⚠️  No trades generated. Consider:")
        print("  - Lowering min_confluence_score")
        print("  - Adjusting EMA periods")
        print("  - Checking data quality")
    
    elif results.get("win_rate", 0) < 50:
        print("⚠️  Win rate below 50%. Consider:")
        print("  - Increasing confluence threshold")
        print("  - Adding more filters")
        print("  - Adjusting SL/TP ratios")
    
    elif results.get("profit_factor", 0) < 1.5:
        print("⚠️  Profit factor below 1.5. Consider:")
        print("  - Increasing take profit distance")
        print("  - Reducing stop loss distance")
        print("  - Adding momentum filters")
    
    else:
        print("✓ Strategy shows promise!")
        print("  - Ready for paper trading")
        print("  - Monitor live performance")
        print("  - Adjust parameters as needed")
    
    print("-" * 60 + "\n")


if __name__ == "__main__":
    main()
