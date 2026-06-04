# Trading System Architecture

## Overview

This is a production-grade, modular trading system designed with clean architecture principles. Each component has a single responsibility and communicates through well-defined interfaces.

## Design Principles

1. **Modularity**: Each module is independent and testable
2. **Abstraction**: Interfaces allow easy swapping of implementations
3. **Separation of Concerns**: Data, strategy, risk, execution are separate
4. **Human-in-the-Loop**: User approval before execution
5. **Risk-First**: Risk management is built into every decision
6. **Auditability**: Complete logging for compliance

## Component Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    TRADING SYSTEM                           │
│                   (trading_system.py)                       │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
    ┌────────┐          ┌──────────┐          ┌──────────┐
    │  DATA  │          │ STRATEGY │          │   RISK   │
    └────────┘          └──────────┘          └──────────┘
        │                     │                     │
        ├─ fetch_gold_data    ├─ signal_generator  ├─ position_sizer
        ├─ resample_data      ├─ confluence_score  ├─ risk_manager
        └─ add_indicators     └─ entry_logic       └─ drawdown_tracking
                                  └─ exit_logic
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
                    ▼                   ▼
            ┌──────────────┐      ┌──────────────┐
            │  EXECUTION   │      │ NOTIFICATION │
            └──────────────┘      └──────────────┘
                    │                   │
            ├─ order_manager      ├─ cli_notifier
            ├─ paper_broker       ├─ telegram_notifier
            └─ mt5_broker         └─ signal_approval
                    │                   │
                    └─────────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │    LOGGING       │
                    └──────────────────┘
                              │
                    ├─ trade_logger
                    └─ signal_logger
```

## Module Details

### 1. Config Module (`config/`)

**Responsibility**: Centralized configuration management

**Components**:
- `settings.py`: Dataclass-based configuration

**Key Classes**:
- `RiskConfig`: Risk management parameters
- `StrategyConfig`: Strategy parameters
- `ExecutionConfig`: Execution parameters
- `NotificationConfig`: Notification parameters

**Usage**:
```python
from config import RISK_CONFIG, STRATEGY_CONFIG

print(RISK_CONFIG.risk_per_trade)  # 0.02 (2%)
print(STRATEGY_CONFIG.ema_fast)    # 20
```

### 2. Data Module (`data/`)

**Responsibility**: Data fetching and preparation

**Components**:
- `data_fetch.py`: Fetch OHLCV data from Yahoo Finance

**Key Functions**:
- `fetch_gold_data()`: Fetch XAUUSD data
- `fetch_multiple_timeframes()`: Fetch multiple TFs for confirmation
- `resample_data()`: Resample to different timeframes
- `add_data_quality_checks()`: Validate data

**Usage**:
```python
from data import fetch_gold_data

df = fetch_gold_data(
    symbol="GC=F",
    interval="15m",
    period="7d"
)
```

### 3. Indicators Module (`indicators/`)

**Responsibility**: Technical analysis and signal generation

**Components**:
- `indicators.py`: Core technical indicators
- `momentum.py`: Confluence scoring and structure analysis

**Key Functions**:
- `add_all_indicators()`: Add EMA, ATR, RSI, MACD
- `calculate_confluence_score()`: Multi-factor signal confidence
- `detect_structure_break()`: Detect BOS
- `detect_pullback()`: Detect pullback entries
- `add_structure_levels()`: Add key levels

**Indicators**:
- EMA (Exponential Moving Average)
- ATR (Average True Range)
- RSI (Relative Strength Index)
- MACD (Moving Average Convergence Divergence)

**Confluence Factors** (weighted):
- Trend alignment (40%): EMA crossover
- Momentum (30%): RSI, MACD
- Structure (20%): Price near key levels
- Trend slope (10%): EMA direction

**Usage**:
```python
from indicators import add_all_indicators, calculate_confluence_score

df = add_all_indicators(df, config.strategy)
score = calculate_confluence_score(df.iloc[-1], config.strategy)
```

### 4. Strategy Module (`strategy/`)

**Responsibility**: Trade signal generation with reasoning

**Components**:
- `signal_generator.py`: Signal generation engine

**Key Classes**:
- `TradeSignal`: Dataclass representing a complete trade signal
- `SignalGenerator`: Generates signals from market data

**Signal Components**:
- Direction: BUY or SELL
- Entry Price: Current price
- Stop Loss: ATR-based
- Take Profit: ATR-based with RR ratio
- Position Size: Risk-based
- Confluence Score: 0-1 confidence
- Reasoning: Human-readable explanation

**Entry Logic**:
1. Break of Structure (BOS)
   - Bullish: Close > recent high
   - Bearish: Close < recent low

2. Pullback Entry
   - Bullish: Price touches EMA50 from above
   - Bearish: Price touches EMA50 from below

3. Trend + Confluence
   - Uptrend + confluence > 70%
   - Downtrend + confluence > 70%

**Exit Logic**:
- Stop Loss: Entry ± (ATR × 1.5)
- Take Profit: Entry ± (ATR × 3.0)
- Risk/Reward: Configurable (default 1:2)

**Usage**:
```python
from strategy import SignalGenerator

generator = SignalGenerator(config.strategy)
signal = generator.generate_signal(df, position_size=0.5)

if signal:
    print(signal)  # Pretty-printed signal
```

### 5. Risk Module (`risk/`)

**Responsibility**: Position sizing and risk management

**Components**:
- `position_sizing.py`: Risk-based position sizing
- `risk_manager.py`: Risk constraints and tracking

**Key Classes**:
- `PositionSizer`: Calculates position size
- `PositionSize`: Position sizing result
- `RiskManager`: Tracks risk metrics
- `Trade`: Completed trade record
- `RiskMetrics`: Current risk state

**Position Sizing Formula**:
```
Risk Amount = Account Balance × Risk %
SL Distance = |Entry - SL|
Position Size = Risk Amount / SL Distance
```

**Risk Constraints**:
- Fixed % risk per trade (default 2%)
- Max trades per day (default 5)
- Max drawdown % (default 10%)
- Cooldown between trades (default 30 min)

**Usage**:
```python
from risk import PositionSizer, RiskManager

sizer = PositionSizer(config.risk)
position = sizer.calculate_position_size(
    account_balance=10000,
    entry_price=2050.50,
    stop_loss=2045.20,
    take_profit=2060.80,
)

manager = RiskManager(config.risk)
metrics = manager.get_risk_metrics()
```

### 6. Execution Module (`execution/`)

**Responsibility**: Order management and execution

**Components**:
- `order_manager.py`: Order lifecycle management
- `paper_broker.py`: Paper trading simulation

**Key Classes**:
- `Order`: Single order representation
- `OrderStatus`: Order status enum
- `OrderManager`: Order tracking
- `PaperBroker`: Paper trading broker

**Order Lifecycle**:
```
PENDING → OPEN → CLOSED
              ↓
           CANCELLED/REJECTED
```

**Usage**:
```python
from execution import PaperBroker

broker = PaperBroker(initial_balance=10000)

order = broker.place_order(
    symbol="XAUUSD",
    direction="BUY",
    entry_price=2050.50,
    stop_loss=2045.20,
    take_profit=2060.80,
    position_size=0.5,
)

# Monitor
if broker.check_take_profit(order.order_id, current_price):
    broker.close_order(order.order_id, current_price, "TP")
```

### 7. Notifications Module (`notifications/`)

**Responsibility**: User communication and signal approval

**Components**:
- `notifier.py`: Abstract notifier interface
- `cli_notifier.py`: CLI-based notifications

**Key Classes**:
- `Notifier`: Abstract base class
- `CLINotifier`: Terminal-based implementation

**Notification Flow**:
1. Display signal to user
2. Wait for response (Approve/Reject/Modify)
3. If modify: allow editing SL/TP
4. Return user action

**Usage**:
```python
from notifications import CLINotifier

notifier = CLINotifier()
notifier.send_signal(signal)
response = notifier.get_user_response()  # "APPROVE", "REJECT", "MODIFY"

if response == "MODIFY":
    signal = notifier.get_modified_signal(signal)
```

### 8. Logging Module (`trade_logging/`)

**Responsibility**: Trade and signal logging

**Components**:
- `trade_logger.py`: CSV-based logging

**Key Classes**:
- `TradeLogger`: Logs trades and signals

**Log Files**:
- `logs/trades.csv`: All executed trades
- `logs/signals.csv`: All generated signals

**Usage**:
```python
from trade_logging import TradeLogger

logger = TradeLogger("logs")
logger.log_trade(order)
logger.log_signal(signal, user_action="APPROVE")

summary = logger.get_trades_summary()
```

### 9. Backtesting Module (`backtesting/`)

**Responsibility**: Strategy validation on historical data

**Components**:
- `backtest_engine.py`: Backtesting engine

**Key Classes**:
- `BacktestEngine`: Runs backtest

**Usage**:
```python
from backtesting import BacktestEngine

engine = BacktestEngine(config)
results = engine.run(historical_df, auto_approve=True)
engine.print_results(results)
```

### 10. Main Orchestrator (`trading_system.py`)

**Responsibility**: Coordinates all modules

**Key Class**:
- `TradingSystem`: Main orchestrator

**Workflow**:
1. Fetch market data
2. Generate signal
3. Request user approval
4. Execute trade
5. Monitor position
6. Log results

**Usage**:
```python
from trading_system import TradingSystem

system = TradingSystem()
system.run_once()  # One complete cycle
```

## Data Flow

### Signal Generation Flow

```
Market Data (OHLCV)
        │
        ▼
Add Indicators (EMA, ATR, RSI, MACD)
        │
        ▼
Detect Structure (BOS, Pullback, Levels)
        │
        ▼
Calculate Confluence Score
        │
        ▼
Evaluate Entry Conditions
        │
        ├─ BOS? → Signal
        ├─ Pullback? → Signal
        └─ Trend + Confluence? → Signal
        │
        ▼
Calculate SL/TP (ATR-based)
        │
        ▼
Calculate Position Size (Risk-based)
        │
        ▼
TradeSignal Object
```

### Execution Flow

```
TradeSignal
        │
        ▼
Display to User
        │
        ▼
Wait for Approval
        │
    ┌───┴───┬────────┬──────┐
    │       │        │      │
    ▼       ▼        ▼      ▼
 APPROVE REJECT  MODIFY   QUIT
    │       │        │      │
    ▼       ▼        ▼      ▼
 Place   Skip    Edit    Exit
 Order   Signal  SL/TP
    │       │        │
    ▼       ▼        ▼
 Order   Log    Place
 Open    Signal Order
    │
    ▼
Monitor (SL/TP)
    │
    ├─ SL Hit → Close Order
    ├─ TP Hit → Close Order
    └─ Manual → Close Order
    │
    ▼
Log Trade
    │
    ▼
Update Risk Metrics
```

## Extension Points

### 1. Custom Strategy

Extend `SignalGenerator`:
```python
class CustomStrategy(SignalGenerator):
    def _evaluate_entry_conditions(self, df, latest, confluence):
        # Custom logic
        pass
```

### 2. Custom Notifier

Implement `Notifier`:
```python
class TelegramNotifier(Notifier):
    def send_signal(self, signal):
        # Send to Telegram
        pass
```

### 3. Custom Broker

Implement broker interface:
```python
class MT5Broker:
    def place_order(self, ...):
        # Connect to MT5
        pass
```

### 4. Custom Indicators

Add to `indicators/`:
```python
def bollinger_bands(series, period=20, std_dev=2):
    # Custom indicator
    pass
```

## Configuration Management

All configuration is centralized in `config/settings.py`:

```python
# Risk Management
RISK_CONFIG = RiskConfig(
    risk_per_trade=0.02,           # 2% per trade
    max_trades_per_day=5,          # Max 5 trades
    max_drawdown_percent=10.0,     # Stop at 10% DD
    cooldown_minutes=30,           # 30 min between trades
)

# Strategy
STRATEGY_CONFIG = StrategyConfig(
    ema_fast=20,                   # Fast EMA
    ema_slow=50,                   # Slow EMA
    min_confluence_score=0.6,      # Min 60% confidence
)

# Execution
EXECUTION_CONFIG = ExecutionConfig(
    broker="paper",                # Paper or MT5
    account_balance=10000.0,       # Starting balance
)

# Notifications
NOTIFICATION_CONFIG = NotificationConfig(
    method="cli",                  # CLI or Telegram
    log_dir="logs",                # Log directory
)
```

## Error Handling

Each module has error handling:

1. **Data Module**: Handles network errors, missing data
2. **Strategy Module**: Validates indicators, handles NaN values
3. **Risk Module**: Validates position size, checks constraints
4. **Execution Module**: Handles order failures, tracks state
5. **Notifications Module**: Handles user input errors

## Testing Strategy

1. **Unit Tests**: Test each module independently
2. **Integration Tests**: Test module interactions
3. **Backtesting**: Validate strategy on historical data
4. **Paper Trading**: Test on live data without real money

## Performance Considerations

1. **Data Fetching**: Cached to avoid repeated API calls
2. **Indicator Calculation**: Vectorized using pandas
3. **Signal Generation**: O(1) per bar
4. **Order Management**: O(1) lookups using dictionaries

## Security Considerations

1. **API Keys**: Store in environment variables
2. **Logging**: Don't log sensitive data
3. **Order Validation**: Verify all parameters before execution
4. **Risk Limits**: Hard stops on drawdown and max trades

## Scalability

1. **Multiple Symbols**: Extend to trade multiple instruments
2. **Multiple Timeframes**: Add higher TF confirmation
3. **Multiple Strategies**: Run multiple strategies in parallel
4. **Distributed Execution**: Run on multiple machines

---

**This architecture is designed for production use with proper testing and validation.**
