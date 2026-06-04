# Software Architecture Document
**Product:** AlgoEdge Trading Platform  
**Version:** 1.0  
**Date:** 2026-06-03  
**Author:** Software Architect / Senior Quant Developer

---

## 1. Architecture Overview

AlgoEdge follows a **Layered Hexagonal Architecture** — the business logic (strategies, risk, portfolio) is at the center, isolated from infrastructure concerns (data sources, brokers, notifications) by well-defined interfaces (ports and adapters).

This allows the same strategy and risk code to run unchanged whether the underlying data comes from Yahoo Finance or CoinDCX, and whether execution is paper or live.

```
┌─────────────────────────────────────────────────────────────────────┐
│                         CLI / Telegram Interface                    │
│                     (src/interfaces/ — entry points)                │
└─────────────────────────┬───────────────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────────────┐
│                      Engine / Orchestration Layer                   │
│              (src/engine/trading_engine.py, run_modes.py)           │
│   BacktestMode │ WalkForwardMode │ PaperMode │ LiveMode             │
└───┬────────┬───────────┬──────────────┬───────────────┬─────────────┘
    │        │           │              │               │
┌───▼──┐ ┌──▼────┐ ┌────▼──────┐ ┌────▼─────┐ ┌──────▼──────┐
│ Data │ │Indic- │ │ Strategy  │ │  Risk    │ │  Execution  │
│Layer │ │ators  │ │  Layer    │ │  Layer   │ │   Layer     │
└───┬──┘ └──┬────┘ └────┬──────┘ └────┬─────┘ └──────┬──────┘
    │        │           │              │               │
┌───▼────────▼───────────▼──────────────▼───────────────▼─────────────┐
│                        Portfolio Layer                               │
│              (src/portfolio/ — cross-asset state)                   │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│                        Analytics & Logging Layer                    │
│        (src/analytics/, src/logging_/ — reporting, persistence)    │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│                      Notification Layer                             │
│              (src/notifications/ — Telegram, CLI)                  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. Target Project Structure

```
algoedge/
│
├── src/                                 # All production source code
│   │
│   ├── config/                          # Configuration management
│   │   ├── __init__.py
│   │   ├── settings.py                  # Dataclass configs for all modules
│   │   ├── asset_registry.py            # Supported assets and their params
│   │   └── loader.py                    # Load config from env vars / .env / YAML
│   │
│   ├── data/                            # Market Data Layer
│   │   ├── __init__.py
│   │   ├── base.py                      # DataSource ABC (interface)
│   │   ├── providers/
│   │   │   ├── __init__.py
│   │   │   ├── yahoo_finance.py         # Yahoo Finance provider (GC=F, etc.)
│   │   │   ├── coindcx.py               # CoinDCX REST API provider
│   │   │   └── csv_file.py              # Local CSV/Parquet file provider
│   │   ├── cache.py                     # Local disk caching layer
│   │   ├── quality.py                   # Data quality checks, gap detection
│   │   └── resampler.py                 # OHLCV resampling utilities
│   │
│   ├── indicators/                      # Indicators Layer
│   │   ├── __init__.py
│   │   ├── trend.py                     # EMA, SMA, WMA, ADX
│   │   ├── momentum.py                  # RSI, MACD, Stochastic
│   │   ├── volatility.py                # ATR, Bollinger Bands, Keltner Channels
│   │   ├── volume.py                    # OBV, VWAP, Volume MA
│   │   ├── structure.py                 # BOS detection, key levels, pullback
│   │   └── confluence.py               # Multi-factor confluence scoring
│   │
│   ├── strategy/                        # Strategy Layer
│   │   ├── __init__.py
│   │   ├── base.py                      # Strategy ABC with standard interface
│   │   ├── registry.py                  # Strategy registry / factory
│   │   ├── context.py                   # MarketContext dataclass
│   │   └── strategies/
│   │       ├── __init__.py
│   │       └── ema_bos_pullback.py      # Ported from Phase 1 (refactored)
│   │
│   ├── signals/                         # Signal Layer
│   │   ├── __init__.py
│   │   ├── models.py                    # TradeSignal, SignalStatus dataclasses
│   │   └── filters.py                   # Pre-trade signal filtering pipeline
│   │
│   ├── risk/                            # Risk Layer
│   │   ├── __init__.py
│   │   ├── position_sizing.py           # Fixed %, Kelly, volatility-adjusted
│   │   ├── trade_risk.py                # Per-trade risk checks (from Phase 1)
│   │   ├── portfolio_risk.py            # Cross-asset exposure, aggregate DD
│   │   └── guard/                       # Risk guard sub-system (from Phase 1)
│   │       ├── __init__.py
│   │       ├── decision_engine.py
│   │       ├── cooldown.py
│   │       ├── daily_lock.py
│   │       ├── regime_filter.py
│   │       ├── session_filter.py
│   │       └── signal_quality.py
│   │
│   ├── execution/                       # Execution Layer
│   │   ├── __init__.py
│   │   ├── base.py                      # Broker ABC (interface)
│   │   ├── order.py                     # Order, OrderStatus, OrderType models
│   │   ├── order_manager.py             # Order lifecycle tracker
│   │   ├── paper_broker.py              # Paper trading simulation
│   │   └── brokers/
│   │       ├── __init__.py
│   │       └── coindcx_broker.py        # CoinDCX live execution (Phase 2)
│   │
│   ├── portfolio/                       # Portfolio Layer (NEW)
│   │   ├── __init__.py
│   │   ├── portfolio.py                 # Portfolio state (positions, equity, cash)
│   │   ├── position.py                  # Position model (open/closed)
│   │   └── equity_curve.py             # Equity curve recorder
│   │
│   ├── analytics/                       # Analytics Layer
│   │   ├── __init__.py
│   │   ├── metrics.py                   # Core metrics (PF, WR, Sharpe, Sortino)
│   │   ├── reports.py                   # Report generation (CSV, JSON)
│   │   └── validation/
│   │       ├── __init__.py
│   │       ├── in_out_sample.py         # In/out-of-sample split validator
│   │       └── walk_forward/            # Walk-forward engine (ported from Phase 1)
│   │           ├── __init__.py
│   │           ├── config.py
│   │           ├── evaluator.py
│   │           ├── splitter.py
│   │           ├── stability.py
│   │           ├── reporting.py
│   │           └── regime_analysis.py
│   │
│   ├── notifications/                   # Notification Layer
│   │   ├── __init__.py
│   │   ├── base.py                      # Notifier ABC
│   │   ├── cli_notifier.py              # Terminal-based (from Phase 1)
│   │   └── telegram_notifier.py         # Telegram Bot implementation (NEW)
│   │
│   ├── logging_/                        # Logging & Persistence Layer
│   │   ├── __init__.py
│   │   ├── trade_logger.py              # Logs trades (CSV + SQLite)
│   │   ├── signal_logger.py             # Logs signals
│   │   └── db.py                        # SQLite schema and connection manager
│   │
│   └── engine/                          # Orchestration Layer
│       ├── __init__.py
│       ├── trading_engine.py            # Main multi-asset engine (replaces TradingSystem)
│       └── run_modes/
│           ├── __init__.py
│           ├── backtest_mode.py         # Historical backtest runner
│           ├── walk_forward_mode.py     # Walk-forward runner
│           ├── paper_mode.py            # Paper trading runner
│           └── live_mode.py             # Live trading runner
│
├── cli/                                 # Command-line entry points
│   ├── __init__.py
│   ├── main.py                          # `algoedge run` — live/paper trading
│   ├── backtest.py                      # `algoedge backtest` — historical
│   ├── validate.py                      # `algoedge validate` — in/out-of-sample
│   └── walk_forward.py                  # `algoedge walkforward` — WF validation
│
├── tests/                               # Test suite
│   ├── __init__.py
│   ├── conftest.py                      # Shared fixtures, sample data generators
│   ├── unit/
│   │   ├── test_indicators.py
│   │   ├── test_confluence.py
│   │   ├── test_signal_generator.py
│   │   ├── test_position_sizing.py
│   │   ├── test_risk_guard.py
│   │   ├── test_paper_broker.py
│   │   └── test_walk_forward_splitter.py
│   └── integration/
│       ├── test_backtest_engine.py
│       └── test_portfolio.py
│
├── data_cache/                          # Local data cache (gitignored)
├── logs/                                # Run artifacts (gitignored)
├── docs/                                # All documentation
│   ├── PRD.md
│   ├── ARCHITECTURE.md                  # This file
│   ├── REPOSITORY_AUDIT.md
│   ├── CLEANUP_PLAN.md
│   ├── ROADMAP.md
│   └── TECHNICAL_DEBT.md
│
├── .env.example                         # Example secrets template
├── .gitignore
├── requirements.txt                     # Pinned production dependencies
├── requirements-dev.txt                 # Dev/test dependencies
├── pyproject.toml                       # Project metadata, tool config
└── README.md                            # Single consolidated README
```

---

## 3. Layer Definitions and Responsibilities

### 3.1 Data Layer (`src/data/`)

**Responsibility:** Fetch, validate, cache, and normalize OHLCV data from any source.

**Key Interface — `DataSource` ABC:**
```python
class DataSource(ABC):
    @abstractmethod
    def fetch(self, symbol: str, interval: str, start: datetime, end: datetime) -> pd.DataFrame: ...
    
    @abstractmethod
    def supports_symbol(self, symbol: str) -> bool: ...
```

**Adapters:**
- `YahooFinanceProvider` — commodity futures via `yfinance`
- `CoinDCXProvider` — crypto OHLCV via CoinDCX REST API
- `CSVFileProvider` — offline research from local files

**Data contract:** All providers return a DataFrame with lowercase columns `[open, high, low, close, volume]` and a `DatetimeIndex` named `timestamp`.

---

### 3.2 Indicators Layer (`src/indicators/`)

**Responsibility:** Pure stateless functions that take a DataFrame and return a Series or modified DataFrame.

**No dependencies** on config, data sources, strategies, or execution. All functions are vectorized and NaN-safe.

**Key exports:**
```python
# trend.py
def ema(series, period) -> pd.Series
def sma(series, period) -> pd.Series

# volatility.py  
def atr(df, period) -> pd.Series
def bollinger_bands(series, period, std_dev) -> tuple[pd.Series, pd.Series, pd.Series]

# momentum.py
def rsi(series, period) -> pd.Series
def macd(series, fast, slow, signal) -> tuple[pd.Series, pd.Series, pd.Series]

# structure.py
def detect_bos(df, lookback) -> pd.Series
def detect_pullback(df) -> pd.Series
def add_structure_levels(df, lookback) -> pd.DataFrame

# confluence.py
def directional_confluence_score(row, config, direction) -> float
```

---

### 3.3 Strategy Layer (`src/strategy/`)

**Responsibility:** Produce trade signals from a `MarketContext`.

**Key Interface — `Strategy` ABC:**
```python
class Strategy(ABC):
    @abstractmethod
    def name(self) -> str: ...
    
    @abstractmethod
    def prepare(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add required indicators to the DataFrame."""
        ...
    
    @abstractmethod
    def generate_signal(self, context: MarketContext) -> Optional[TradeSignal]: ...
```

**`MarketContext`** is a frozen dataclass containing the OHLCV DataFrame (with indicators pre-computed), symbol, timeframe, current timestamp, and account state reference.

**Current strategies:**
- `EmaBOSPullbackStrategy` — ported directly from Phase 1, made asset-agnostic

---

### 3.4 Risk Layer (`src/risk/`)

**Two sub-concerns:**

**a) Per-trade risk** (`trade_risk.py`, `position_sizing.py`, `guard/`)  
The risk-guard sub-system is ported largely unchanged from Phase 1. It gates individual signals through: daily loss lock, cooldown, session filter, regime filter, signal quality scorer.

**b) Portfolio risk** (`portfolio_risk.py`)  
New in v1.0. Enforces:
- Maximum number of simultaneous open positions across all assets
- Maximum aggregate capital at risk (sum of all position notional values)
- Portfolio-level max drawdown threshold

---

### 3.5 Execution Layer (`src/execution/`)

**Key Interface — `Broker` ABC:**
```python
class Broker(ABC):
    @abstractmethod
    def place_order(self, signal: TradeSignal, symbol: str, position_size: float) -> Order: ...
    
    @abstractmethod
    def close_order(self, order_id: str, exit_price: float, reason: str) -> bool: ...
    
    @abstractmethod
    def get_balance(self) -> float: ...
    
    @abstractmethod
    def get_open_orders(self) -> list[Order]: ...
```

**Implementations:**
- `PaperBroker` — in-memory simulation, slippage/commission simulation
- `CoinDCXBroker` — REST API live execution (Phase 2)

---

### 3.6 Portfolio Layer (`src/portfolio/`)

**New in v1.0.** Maintains the authoritative state of the trading account.

```python
class Portfolio:
    def __init__(self, initial_capital: float, broker: Broker): ...
    
    def open_position(self, order: Order) -> None: ...
    def close_position(self, order: Order) -> None: ...
    def get_equity(self) -> float: ...
    def get_open_positions(self) -> list[Position]: ...
    def get_drawdown(self) -> float: ...
    def get_equity_curve(self) -> pd.DataFrame: ...
```

---

### 3.7 Analytics Layer (`src/analytics/`)

Stateless functions that compute metrics from trade lists and equity curves.

```python
def compute_metrics(trades: list[dict]) -> dict:
    """Returns win_rate, profit_factor, expectancy, Sharpe, Sortino, Calmar, max_dd, ..."""

def generate_report(metrics: dict, breakdown_by: list[str]) -> pd.DataFrame: ...
```

---

### 3.8 Notification Layer (`src/notifications/`)

**Key Interface — `Notifier` ABC** (unchanged from Phase 1):
```python
class Notifier(ABC):
    @abstractmethod
    def send_signal(self, signal: TradeSignal) -> bool: ...
    
    @abstractmethod
    def send_message(self, message: str) -> bool: ...
    
    @abstractmethod
    def get_user_response(self, timeout_seconds: int) -> str: ...
```

**New: `TelegramNotifier`**
- Uses `python-telegram-bot` v20+
- Sends formatted signal cards with inline Approve/Reject buttons (Phase 2)
- Sends trade execution confirmations
- Sends daily summaries at configurable UTC hour

---

### 3.9 Engine Layer (`src/engine/`)

The engine coordinates the layers above for each run mode.

**`TradingEngine`** replaces the Phase 1 `TradingSystem`:
```python
class TradingEngine:
    def __init__(self, config: PlatformConfig): ...
    
    def run_backtest(self, symbol: str, df: pd.DataFrame) -> dict: ...
    def run_paper(self) -> None: ...  # Continuous loop, multi-asset
    def run_live(self) -> None: ...
```

The key difference from Phase 1: the engine manages **a list of `AssetContext` objects** (one per configured symbol), iterating over all of them each cycle. Each `AssetContext` holds its own strategy instance, data buffer, and signal state.

---

## 4. Key Design Decisions

### Decision 1: ABCs for all external interfaces
**Rationale:** Allows swapping Yahoo Finance → CoinDCX → any future provider without touching strategy or risk code. Same for brokers.

### Decision 2: `MarketContext` object over raw DataFrame
**Rationale:** Decouples strategies from knowing how data is fetched. Makes strategies testable with synthetic data.

### Decision 3: Risk guard remains synchronous and stateful
**Rationale:** The Phase 1 risk guard is well-designed and functionally correct. Making it async would add complexity with no benefit at this stage.

### Decision 4: SQLite for persistence (not just CSV)
**Rationale:** CSV files are not queryable. SQLite adds zero infrastructure overhead and enables SQL-based analytics queries.

### Decision 5: No async in Phase 2, designed for Phase 3
**Rationale:** Multi-asset is achieved via a synchronous loop over configured assets. For < 10 assets on 15m timeframes, this is sufficient. Async event loop is a Phase 3 concern when handling streaming data.

### Decision 6: Single `requirements.txt` with pinned versions
**Rationale:** Reproducibility. Phase 1 uses `>=` ranges which risk silent breaking changes.

---

## 5. Data Flow Diagrams

### 5.1 Signal Generation Flow (per asset, per cycle)

```
DataSource.fetch(symbol, interval)
           │
           ▼
     Data Cache Check
           │
           ▼
     Quality.validate(df)
           │
           ▼
  Strategy.prepare(df)  ← adds indicators
           │
           ▼
  Strategy.generate_signal(MarketContext)
           │
           ▼
  RiskGuard.evaluate(signal, df)
           │
     ┌─────┴──────┐
  REJECT       APPROVED
     │              │
  Log signal    PortfolioRisk.check(signal)
                    │
              ┌─────┴──────┐
           REJECT       APPROVED
              │              │
           Log signal    PositionSizer.size(signal)
                             │
                             ▼
                      Notifier.send_signal(signal)
                             │
                    [Human-in-loop response]
                             │
                     ┌───────┴───────┐
                  REJECT         APPROVE
                     │               │
                  Log signal    Broker.place_order()
                                     │
                                     ▼
                              Portfolio.open_position()
                                     │
                                     ▼
                              Logger.log_trade()
```

### 5.2 Backtest Flow

```
CSVFileProvider.fetch() or DataCache.load()
           │
           ▼
BacktestEngine.run(df, symbol)
           │
           ├── For each bar i in df:
           │       ├── Check open orders for SL/TP
           │       ├── Strategy.generate_signal(df[:i])
           │       ├── RiskGuard.evaluate(signal)
           │       ├── PositionSizer.size(signal)
           │       └── PaperBroker.place_order()
           │
           ▼
Analytics.compute_metrics(trades)
           │
           ▼
Reports.write(output_dir)
```

---

## 6. Configuration Architecture

All configuration uses frozen dataclasses, loaded from environment variables or YAML.

```python
@dataclass(frozen=True)
class PlatformConfig:
    assets: list[AssetConfig]
    data: DataConfig
    strategy: StrategyConfig
    risk: RiskConfig
    risk_guard: RiskGuardConfig
    execution: ExecutionConfig
    notification: NotificationConfig
    analytics: AnalyticsConfig
    logging: LoggingConfig

@dataclass(frozen=True)  
class AssetConfig:
    symbol: str           # "XAUUSD", "BTC/USDT", "ETH/USDT"
    exchange: str         # "yahoo", "coindcx"
    timeframe: str        # "15m", "1h"
    data_source: str      # maps to DataSource provider
    enabled: bool = True
```

---

## 7. Security Architecture

| Concern | Approach |
|---------|----------|
| API keys | Environment variables + `.env` file (gitignored) |
| Telegram token | Environment variable `TELEGRAM_BOT_TOKEN` |
| CoinDCX credentials | Environment variables `COINDCX_API_KEY`, `COINDCX_SECRET` |
| Trade approvals | Human-in-loop via CLI or Telegram (configurable) |
| Configuration | YAML config files, never hardcode credentials |
| Log sanitization | Never log API keys or raw credentials |

---

## 8. Migration Path from Phase 1

```
Phase 1 Module              →  New Location
─────────────────────────────────────────────────────────
config/settings.py          →  src/config/settings.py + asset_registry.py
data/data_fetch.py          →  src/data/providers/yahoo_finance.py + cache.py
indicators/indicators.py    →  src/indicators/trend.py + volatility.py + momentum.py
indicators/momentum.py      →  src/indicators/structure.py + confluence.py
strategy/signal_generator.py→  src/strategy/strategies/ema_bos_pullback.py
risk/position_sizing.py     →  src/risk/position_sizing.py (unchanged)
risk/risk_manager.py        →  src/risk/trade_risk.py (refactored)
risk_guard/                 →  src/risk/guard/ (direct copy, minor fixes)
execution/order_manager.py  →  src/execution/order.py + order_manager.py
execution/paper_broker.py   →  src/execution/paper_broker.py (fixed get_equity)
notifications/              →  src/notifications/ (+ telegram_notifier.py added)
trade_logging/              →  src/logging_/trade_logger.py + db.py
backtesting/backtest_engine →  src/engine/run_modes/backtest_mode.py
validation/walk_forward/    →  src/analytics/validation/walk_forward/
trading_system.py           →  src/engine/trading_engine.py
main.py                     →  cli/main.py
backtest.py                 →  cli/backtest.py
walk_forward.py             →  cli/walk_forward.py
validation.py               →  cli/validate.py
```

---

*End of Architecture Document*
