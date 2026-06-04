# Quick Start Guide

## 5-Minute Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run Live Trading System

```bash
python main.py
```

The system will:
- Fetch latest XAUUSD data
- Generate a trade signal
- Display it in your terminal
- Wait for your approval

### 3. Respond to Signal

When you see the signal:
```
[A]pprove  - Execute the trade
[R]eject   - Skip this signal
[M]odify   - Edit SL/TP before executing
[Q]uit     - Exit the system
```

Press `A` to approve and execute the trade.

---

## Run Backtest

Test the strategy on historical data:

```bash
python backtest.py
```

This will:
- Fetch 1 year of historical data
- Run the strategy automatically
- Show performance metrics
- Provide recommendations

---

## Configuration

Edit `config/settings.py` to customize:

### Risk Settings
```python
RISK_CONFIG = RiskConfig(
    risk_per_trade=0.02,           # Risk 2% per trade
    max_trades_per_day=5,          # Max 5 trades/day
    max_drawdown_percent=10.0,     # Stop if drawdown > 10%
    cooldown_minutes=30,           # Wait 30 min between trades
)
```

### Strategy Settings
```python
STRATEGY_CONFIG = StrategyConfig(
    ema_fast=20,                   # Fast EMA period
    ema_slow=50,                   # Slow EMA period
    min_confluence_score=0.6,      # Min 60% signal confidence
    atr_multiplier_sl=1.5,         # SL = ATR × 1.5
    atr_multiplier_tp=3.0,         # TP = ATR × 3.0
)
```

### Execution Settings
```python
EXECUTION_CONFIG = ExecutionConfig(
    broker="paper",                # "paper" for simulation
    symbol="XAUUSD",               # Trading symbol
    timeframe="15m",               # 15-minute candles
    account_balance=10000.0,       # Starting balance
)
```

---

## Understanding Signals

### Signal Components

```
Direction:    BUY or SELL
Entry Price:  Current market price
Stop Loss:    Risk limit (ATR-based)
Take Profit:  Profit target (ATR-based)
Position Size: Units to trade (risk-based)
Confidence:   0-100% signal strength
```

### Confluence Score

The system rates each signal 0-100%:
- **< 50%**: Weak signal, skip
- **50-70%**: Moderate signal, consider
- **> 70%**: Strong signal, good entry

### Entry Reasons

1. **Break of Structure (BOS)**
   - Price breaks above/below recent high/low
   - Strong trend continuation signal

2. **Pullback**
   - Price retraces to EMA50
   - Good entry on trend resumption

3. **Trend + Confluence**
   - Uptrend/downtrend confirmed
   - Multiple indicators aligned

---

## Workflow Example

### Step 1: System Starts
```
📊 Fetching XAUUSD data (7d)...
✓ Fetched 672 bars
```

### Step 2: Signal Generated
```
✓ Signal generated: BUY

╔════════════════════════════════════════════════════════════╗
║                    TRADE SIGNAL ALERT                      ║
╠════════════════════════════════════════════════════════════╣
║ Direction:        BUY                                       ║
║ Entry Price:      2050.50                                  ║
║ Stop Loss:        2045.20                                  ║
║ Take Profit:      2060.80                                  ║
║ Position Size:    0.50                                     ║
║ Risk/Reward:      2.00                                     ║
║ Confidence:       75.0%                                    ║
╠════════════════════════════════════════════════════════════╣
║ Trend:            UP                                        ║
║ Structure:        Bullish Pullback                         ║
║ Momentum:         Bullish                                  ║
╚════════════════════════════════════════════════════════════╝
```

### Step 3: User Approval
```
AWAITING YOUR DECISION
Options:
  [A]pprove  - Execute the trade
  [R]eject   - Skip this signal
  [M]odify   - Edit SL/TP before executing
  [Q]uit     - Exit the system

Your choice (A/R/M/Q): a
```

### Step 4: Trade Executed
```
📈 Executing BUY trade...
✓ Order placed: ORD-000001
  Entry: 2050.50
  SL: 2045.20
  TP: 2060.80
  Size: 0.50
```

### Step 5: Trade Monitored
```
📊 Monitoring trade...
✓ Take profit hit at 2060.80
```

### Step 6: Results
```
============================================================
TRADING SYSTEM STATUS
============================================================
Balance:           $10,515.00
Drawdown:          0.00%
Trades Today:      1/5
Can Trade:         ✓ Yes

Trade Statistics:
  Total Trades:    1
  Win Rate:        100.0%
  Profit Factor:   Inf
  Total PnL:       $515.00
============================================================
```

---

## Logs

All trades and signals are logged to `logs/`:

### trades.csv
```
timestamp,order_id,symbol,direction,entry_price,exit_price,position_size,stop_loss,take_profit,pnl,pnl_percent,entry_time,exit_time,duration_minutes,status
2025-05-06T10:30:00,ORD-000001,XAUUSD,BUY,2050.50,2060.80,0.50,2045.20,2060.80,515.00,5.02,2025-05-06T10:30:00,2025-05-06T11:45:00,75,CLOSED
```

### signals.csv
```
timestamp,direction,entry_price,stop_loss,take_profit,position_size,confluence_score,trend,structure,momentum,user_action
2025-05-06T10:30:00,BUY,2050.50,2045.20,2060.80,0.50,0.75,UP,Bullish Pullback,Bullish,APPROVE
```

---

## Troubleshooting

### No signals generated?
1. Lower `min_confluence_score` to 0.5
2. Check market conditions (trending vs ranging)
3. Verify data is fetching correctly

### Trades closing too quickly?
1. Increase `atr_multiplier_sl` and `atr_multiplier_tp`
2. Adjust `risk_reward_ratio` in signal generation
3. Review market volatility

### High drawdown?
1. Reduce `risk_per_trade` to 1%
2. Increase `min_confluence_score` to 0.7
3. Add more filters to entry logic

---

## Next Steps

1. **Run Backtest**: `python backtest.py` to validate strategy
2. **Paper Trade**: Run `python main.py` for several days
3. **Analyze Results**: Review `logs/trades.csv`
4. **Optimize**: Adjust parameters based on results
5. **Go Live**: When confident, integrate with real broker

---

## Key Concepts

### Risk Management
- **Risk per Trade**: Fixed % of account (default 2%)
- **Position Size**: Calculated from risk and SL distance
- **Max Drawdown**: Stop trading if drawdown > 10%
- **Cooldown**: Wait 30 min between trades

### Strategy
- **Trend**: EMA20 > EMA50 (uptrend)
- **Structure**: Break of recent highs/lows
- **Confluence**: Multiple indicators aligned
- **Entry**: BOS, pullback, or trend + confluence

### Execution
- **Paper Trading**: Simulated execution
- **Order Management**: Track open positions
- **Automatic Exit**: Close at SL/TP
- **Logging**: CSV export of all trades

---

## Support

For issues or questions:
1. Check `logs/` for error messages
2. Review `ARCHITECTURE.md` for design details
3. Read `README.md` for comprehensive documentation

---

**Happy Trading! 📈**
