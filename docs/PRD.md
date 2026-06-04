# Product Requirements Document (PRD)
**Product:** AlgoEdge Trading Platform  
**Version:** 1.0  
**Date:** 2026-06-03  
**Author:** Product Owner / Senior Quant Developer  
**Status:** Draft — Approved for Development

---

## 1. Executive Summary

AlgoEdge is a professional, multi-asset algorithmic trading platform built on the foundation of the XAUUSD Phase 1 prototype. The platform enables quant developers and sophisticated traders to research, backtest, validate, and deploy systematic trading strategies across traditional commodity futures and cryptocurrency markets.

The platform follows a full SDLC approach with clearly defined phases, testable requirements, and a clean separation between research, simulation, and live execution environments.

---

## 2. Problem Statement

The current Phase 1 system is a single-asset, single-strategy, synchronous paper-trading tool. Its limitations prevent scale:

- It cannot trade cryptocurrencies or switch between assets without code changes.
- All data comes from Yahoo Finance — no crypto exchange support.
- There is no portfolio layer; risk is managed per-trade, not per-portfolio.
- There is no Telegram notification, no automated execution, and no live broker connectivity.
- There are zero automated tests, making confident refactoring impossible.
- Documentation is fragmented across 13+ files with significant redundancy.

---

## 3. Product Vision

> A modular, extensible, production-grade algorithmic trading platform that supports multi-asset strategy development, rigorous statistical validation, and seamless transition from backtesting through paper trading to live execution — with institutional-grade risk management and real-time monitoring at every stage.

---

## 4. Target Users

| User Persona | Description | Primary Use Case |
|---|---|---|
| Quant Researcher | Develops and validates strategies | Backtesting, Walk-Forward, Optimization |
| Algo Trader | Deploys validated strategies | Paper Trading, Live Trading, Monitoring |
| Risk Manager | Oversees portfolio exposure | Risk Dashboard, Drawdown Alerts, Position Limits |
| Developer | Builds platform extensions | Plugin development, API integration |

---

## 5. Scope

### 5.1 In Scope (Platform v1.0)

- Multi-asset support: XAUUSD, BTC/USDT, ETH/USDT, SOL/USDT, DOGE/USDT
- Data ingestion from Yahoo Finance, CoinDCX REST API, and file-based historical providers
- Technical indicator library (EMA, SMA, ATR, RSI, MACD, Bollinger Bands, VWAP)
- Pluggable strategy framework with signal generation
- Risk management: per-trade sizing, daily loss limits, drawdown controls, portfolio exposure limits
- Execution modes: Historical Backtest, Walk-Forward Validation, Paper Trading, Live Trading
- Telegram notification system for signal alerts, trade execution, and daily summaries
- Performance analytics: equity curve, Sharpe ratio, Sortino ratio, Calmar ratio, regime attribution
- CLI interface for interactive operation
- Structured logging to SQLite (upgradeable to PostgreSQL)
- Full unit and integration test suite

### 5.2 Out of Scope (Future Versions)

- Web/dashboard UI
- Options or derivatives support
- Machine learning-based signal generation
- Tax reporting module
- Multi-user/SaaS deployment
- FIX protocol integration

---

## 6. Functional Requirements

### FR-1: Market Data Layer

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-1.1 | System shall support pluggable data source providers via a `DataSource` abstract interface | P0 |
| FR-1.2 | System shall fetch OHLCV data for any configured symbol from Yahoo Finance | P0 |
| FR-1.3 | System shall fetch OHLCV data for crypto assets from CoinDCX REST API | P0 |
| FR-1.4 | System shall support loading historical data from local CSV/Parquet files | P1 |
| FR-1.5 | System shall cache fetched data locally to avoid redundant API calls | P1 |
| FR-1.6 | System shall detect and report data quality issues (gaps, outliers, missing bars) | P1 |
| FR-1.7 | System shall support multi-timeframe data (1m, 5m, 15m, 1h, 4h, 1d) per symbol | P0 |
| FR-1.8 | System shall resample OHLCV data to any supported timeframe | P2 |

### FR-2: Indicators Layer

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-2.1 | System shall provide EMA, SMA, WMA with configurable periods | P0 |
| FR-2.2 | System shall provide ATR, Bollinger Bands, VWAP | P0 |
| FR-2.3 | System shall provide RSI, MACD, Stochastic oscillators | P0 |
| FR-2.4 | System shall provide volume indicators (OBV, VWAP, Volume MA) | P1 |
| FR-2.5 | System shall support custom indicator registration | P1 |
| FR-2.6 | All indicator functions shall be vectorized (pandas/numpy) and handle NaN gracefully | P0 |

### FR-3: Strategy Layer

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-3.1 | System shall provide a `Strategy` abstract base class with standard interface | P0 |
| FR-3.2 | System shall include EMA Trend-BOS-Pullback strategy (ported from Phase 1) | P0 |
| FR-3.3 | Strategies shall be configurable via parameter dataclasses | P0 |
| FR-3.4 | System shall support a strategy registry for loading strategies by name | P1 |
| FR-3.5 | Strategies shall be asset-agnostic (same strategy class must work on XAUUSD and BTC) | P0 |
| FR-3.6 | Strategy shall receive a standardized `MarketContext` object (OHLCV + indicators) | P1 |

### FR-4: Signal Layer

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-4.1 | System shall produce `TradeSignal` objects with direction, entry, SL, TP, confluence score, and reasoning | P0 |
| FR-4.2 | System shall support signal filtering via configurable pre-trade gates | P0 |
| FR-4.3 | System shall log all generated signals with full metadata | P0 |
| FR-4.4 | Signal quality score (0-100) shall be computed and attached to every signal | P0 |

### FR-5: Risk Layer

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-5.1 | System shall calculate position size using fixed % risk per trade | P0 |
| FR-5.2 | System shall enforce per-asset daily loss limits | P0 |
| FR-5.3 | System shall enforce portfolio-level maximum drawdown | P0 |
| FR-5.4 | System shall enforce maximum simultaneous open positions | P0 |
| FR-5.5 | System shall enforce maximum aggregate portfolio exposure (% of capital) | P1 |
| FR-5.6 | System shall apply cooldown periods after loss events | P0 |
| FR-5.7 | System shall classify market regime (trending/ranging/volatile) and gate signals accordingly | P0 |
| FR-5.8 | System shall enforce session filters (London, NY, Asia windows) | P0 |
| FR-5.9 | System shall support manual news blackout windows | P1 |

### FR-6: Execution Layer

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-6.1 | System shall provide a `Broker` abstract interface | P0 |
| FR-6.2 | System shall provide a `PaperBroker` implementation for simulation | P0 |
| FR-6.3 | System shall provide a `CoinDCXBroker` for live crypto execution | P1 |
| FR-6.4 | System shall support market, limit, and stop orders | P1 |
| FR-6.5 | System shall track order lifecycle (pending → open → closed/cancelled) | P0 |
| FR-6.6 | System shall calculate and record realized PnL per trade | P0 |
| FR-6.7 | System shall calculate unrealized PnL for open positions | P1 |
| FR-6.8 | Paper broker shall simulate slippage and commission | P1 |

### FR-7: Portfolio Layer

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-7.1 | System shall maintain a real-time portfolio state (open positions, cash balance, equity) | P0 |
| FR-7.2 | System shall compute portfolio-level metrics: total equity, drawdown, daily PnL | P0 |
| FR-7.3 | System shall support multi-asset position tracking simultaneously | P0 |
| FR-7.4 | System shall record equity curve with timestamps | P1 |

### FR-8: Analytics Layer

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-8.1 | System shall compute: total trades, win rate, profit factor, expectancy | P0 |
| FR-8.2 | System shall compute: Sharpe ratio, Sortino ratio, Calmar ratio | P1 |
| FR-8.3 | System shall compute: max drawdown, average drawdown, recovery factor | P0 |
| FR-8.4 | System shall generate performance reports broken down by: asset, direction, strategy, regime | P1 |
| FR-8.5 | System shall run walk-forward validation with stability scoring | P0 |
| FR-8.6 | System shall support in-sample / out-of-sample split validation | P0 |
| FR-8.7 | System shall export reports to CSV and optionally JSON | P0 |

### FR-9: Notification Layer

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-9.1 | System shall send Telegram messages for new trade signals | P0 |
| FR-9.2 | System shall send Telegram messages for trade execution (open/close) | P0 |
| FR-9.3 | System shall send daily performance summaries via Telegram | P1 |
| FR-9.4 | System shall send risk-guard rejection alerts via Telegram | P1 |
| FR-9.5 | System shall support human-in-the-loop approval via Telegram inline buttons | P2 |
| FR-9.6 | CLI notifier shall remain available for development/testing | P0 |
| FR-9.7 | Notification config shall load credentials from environment variables | P0 |

### FR-10: Historical Backtesting

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-10.1 | System shall run vectorized backtest on any OHLCV dataset | P0 |
| FR-10.2 | System shall apply full risk-guard logic during backtest (not just signal generation) | P0 |
| FR-10.3 | Backtest shall simulate slippage and commission costs | P1 |
| FR-10.4 | Backtest shall produce a standardized results dict consumable by analytics | P0 |
| FR-10.5 | Backtest shall handle multiple simultaneous open positions correctly | P1 |

### FR-11: Operational Requirements

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-11.1 | All credentials (API keys, Telegram tokens) shall be loaded from environment variables or `.env` file | P0 |
| FR-11.2 | System shall write structured logs using Python `logging` module (not `print()`) | P0 |
| FR-11.3 | System shall persist trade records to SQLite database | P1 |
| FR-11.4 | System shall include a `.gitignore` covering venv, logs, data cache, `.env`, DB files | P0 |
| FR-11.5 | Test coverage shall reach minimum 70% for core modules | P1 |

---

## 7. Non-Functional Requirements

| ID | Requirement | Target |
|----|-------------|--------|
| NFR-1 | Signal generation latency (single asset) | < 500ms |
| NFR-2 | Backtest throughput | > 10,000 bars/second |
| NFR-3 | System startup time | < 10 seconds |
| NFR-4 | Memory usage for 60-day 15m dataset | < 512 MB |
| NFR-5 | Availability (paper/live mode) | Designed for continuous operation |
| NFR-6 | Reproducibility | Same config + data must produce identical backtest results |
| NFR-7 | Configuration validation | System must validate config at startup and fail fast on invalid params |

---

## 8. Constraints and Assumptions

### Constraints
- Python 3.10+ required for match/case and modern type annotation features.
- Live execution initially limited to CoinDCX (crypto) — XAUUSD live trading via MT5 is Phase 3.
- No web UI in v1.0 — CLI and Telegram only.

### Assumptions
- CoinDCX API is available and provides real-time and historical OHLCV data.
- Telegram Bot API credentials will be provisioned by the operator.
- Yahoo Finance data quality is acceptable for commodity futures research.
- The operator runs the system on a stable internet connection (VPS or dedicated machine recommended for live trading).

---

## 9. Success Criteria

| Metric | Phase 2 Target | Phase 3 Target |
|--------|---------------|---------------|
| Supported assets | 5 (XAUUSD, BTC, ETH, SOL, DOGE) | 10+ |
| Test coverage | ≥ 70% | ≥ 85% |
| Telegram notifications working | ✓ | ✓ |
| Live trading (paper) | ✓ multi-asset | — |
| Live trading (real) | — | ✓ CoinDCX |
| Walk-forward validation | ✓ all assets | ✓ |
| Docs coverage | Single consolidated set | Fully versioned |

---

## 10. Out-of-Scope Clarifications

The following were mentioned in the vision but are explicitly deferred:

| Feature | Deferral Reason |
|---------|----------------|
| TradingView webhook integration | Requires web server / public endpoint — Phase 3 |
| Strategy optimization (grid search) | Significant compute, separate tooling — Phase 3 |
| Auto Trade Execution (no human approval) | Requires extensive live testing first — Phase 3 |
| Portfolio tracking dashboard | UI work — post-v1 |

---

*End of PRD*
