# Development Roadmap & Phase-wise Milestones
**Product:** AlgoEdge Trading Platform  
**Date:** 2026-06-03  
**Planning Horizon:** 6 months

---

## Roadmap Summary

```
Phase 0 ── Phase 1 ── Phase 2 ── Phase 3 ── Phase 4 ── Phase 5
 Cleanup   Foundation  Multi-     Live       Analytics  Advanced
 & Infra   Refactor    Asset      Trading    & Ops      Features
 (Week 1)  (Weeks 2-4) (Weeks 5-8)(Wks 9-12)(Wks 13-16)(Wks 17+)
```

---

## Phase 0: Repository Cleanup & Infrastructure Setup
**Duration:** 1 week  
**Goal:** Clean technical slate with proper project infrastructure

### Deliverables
- [ ] Delete 11 redundant/duplicate files (per `docs/CLEANUP_PLAN.md`)
- [ ] Consolidate 13 documentation files into 1 README + `docs/` folder
- [ ] Create `.gitignore` (venv, logs, data cache, .env, DB)
- [ ] Create `.env.example` with all required environment variable keys
- [ ] Update `requirements.txt` with pinned versions
- [ ] Create `requirements-dev.txt` (pytest, black, ruff, mypy)
- [ ] Create `pyproject.toml` with tool configuration
- [ ] Initialize new `src/` and `cli/` directory structure (empty packages with `__init__.py`)
- [ ] Create `tests/` directory with `conftest.py`

### Exit Criteria
- Repository contains no duplicate files
- `.gitignore` is in place
- `pip install -r requirements.txt` succeeds in a fresh venv
- All existing tests pass (when written)
- Documentation reduced to ≤ 8 files total

---

## Phase 1: Foundation Refactoring
**Duration:** 3 weeks  
**Goal:** Migrate all Phase 1 modules into the new `src/` structure with proper interfaces, bug fixes, and test coverage

### Week 1: Core Layer Migration

**Task 1.1 — Config Layer**
- Migrate `config/settings.py` → `src/config/settings.py`
- Add `AssetConfig` dataclass for per-symbol configuration
- Add `loader.py` to read config from `.env` / environment variables
- Add `asset_registry.py` with initial asset definitions (XAUUSD, BTC/USDT, ETH/USDT, SOL/USDT, DOGE/USDT)

**Task 1.2 — Data Layer**
- Create `src/data/base.py` with `DataSource` ABC
- Migrate `data/data_fetch.py` → `src/data/providers/yahoo_finance.py`
- Move caching logic to `src/data/cache.py`
- Move quality checks to `src/data/quality.py`
- Write `tests/unit/test_data_providers.py`

**Task 1.3 — Indicators Layer**
- Migrate `indicators/indicators.py` → `src/indicators/trend.py`, `volatility.py`, `momentum.py`
- Migrate `indicators/momentum.py` → `src/indicators/structure.py`, `confluence.py`
- Delete redundant root `indicators.py` and `structure.py`
- Write `tests/unit/test_indicators.py` (parametrized across several known values)

### Week 2: Strategy, Risk & Execution Migration

**Task 2.1 — Strategy Layer**
- Create `src/strategy/base.py` with `Strategy` ABC
- Create `src/strategy/context.py` with `MarketContext` dataclass
- Migrate `strategy/signal_generator.py` → `src/strategy/strategies/ema_bos_pullback.py`
- Fix late import (`from indicators.momentum import ...` inside method body)
- Write `tests/unit/test_signal_generator.py`

**Task 2.2 — Risk Layer**
- Migrate `risk/position_sizing.py` → `src/risk/position_sizing.py` (unchanged, solid)
- Migrate `risk/risk_manager.py` → `src/risk/trade_risk.py` (fix TD-11: wire `update_balance` calls)
- Migrate `risk_guard/` → `src/risk/guard/` (fix TD-12: `_run_segment` config reference)
- Write `tests/unit/test_risk_guard.py`
- Write `tests/unit/test_position_sizing.py`

**Task 2.3 — Execution Layer**
- Create `src/execution/base.py` with `Broker` ABC
- Migrate `execution/order_manager.py` → `src/execution/order.py` + `order_manager.py`
- Migrate `execution/paper_broker.py` → `src/execution/paper_broker.py` (fix `get_equity`, TD-06)
- Write `tests/unit/test_paper_broker.py`

### Week 3: Supporting Layers & Integration

**Task 3.1 — Portfolio Layer (New)**
- Create `src/portfolio/position.py` (Position model)
- Create `src/portfolio/portfolio.py` (Portfolio state manager)
- Create `src/portfolio/equity_curve.py`
- Write `tests/unit/test_portfolio.py`

**Task 3.2 — Logging Layer**
- Migrate `trade_logging/trade_logger.py` → `src/logging_/trade_logger.py`
- Add `src/logging_/db.py` — SQLite schema, connection manager
- Replace `print()` with `logging` module throughout (TD-21)

**Task 3.3 — Notifications**
- Migrate `notifications/` → `src/notifications/` (unchanged for CLI)
- Stub `src/notifications/telegram_notifier.py` (empty implementation, correct interface)

**Task 3.4 — Engine Migration**
- Migrate `backtesting/backtest_engine.py` → `src/engine/run_modes/backtest_mode.py`
- Migrate `validation/walk_forward/` → `src/analytics/validation/walk_forward/`
- Create `src/engine/trading_engine.py` — new multi-asset orchestrator (single-asset to start)
- Migrate `main.py` → `cli/main.py`, `backtest.py` → `cli/backtest.py`, etc.
- Write `tests/integration/test_backtest_engine.py`

### Phase 1 Exit Criteria
- All existing functionality works identically in the new structure
- `python -m cli.backtest` and `python -m cli.main` run successfully
- Test coverage ≥ 60% for `src/` modules
- No duplicate source files remain
- All `print()` logging replaced with Python `logging` module

---

## Phase 2: Multi-Asset & Telegram
**Duration:** 4 weeks  
**Goal:** Support 5 configured assets and deliver working Telegram notifications

### Week 5: CoinDCX Data Provider

**Task 5.1 — CoinDCX Data Integration**
- Research CoinDCX REST API documentation
- Implement `src/data/providers/coindcx.py`
  - `fetch_ohlcv(symbol, interval, start, end)` → normalized DataFrame
  - Support symbols: BTC/USDT, ETH/USDT, SOL/USDT, DOGE/USDT
  - Handle rate limiting and pagination
- Write integration test with real API call (gated behind `@pytest.mark.live`)

**Task 5.2 — Asset Registry**
- Configure `src/config/asset_registry.py` with all 5 target assets
- Map each asset to its data source provider
- Add per-asset config overrides (different ATR period for crypto, etc.)

### Week 6: Multi-Asset Engine

**Task 6.1 — Multi-Asset TradingEngine**
- Extend `TradingEngine` to iterate over configured asset list each cycle
- Each asset gets its own `AssetContext` (strategy instance, data buffer, signal state)
- Portfolio risk layer gates signals based on aggregate exposure
- Paper broker handles concurrent positions across assets

**Task 6.2 — Portfolio Risk Integration**
- Implement `src/risk/portfolio_risk.py`
- Maximum simultaneous open positions enforcement
- Aggregate exposure check before new position opens
- Portfolio drawdown check (all assets combined)

### Week 7: Telegram Notifications

**Task 7.1 — Telegram Notifier**
- Implement `src/notifications/telegram_notifier.py` using `python-telegram-bot` v21
- Signal alert message (formatted, with emoji indicators)
- Trade executed message (entry, SL, TP, size)
- Trade closed message (with PnL, outcome)
- Daily summary message (equity, trades, best/worst)

**Task 7.2 — Human-in-loop via Telegram**
- Add inline keyboard buttons to signal messages (Approve / Reject)
- Handle button callbacks in polling loop
- Timeout to auto-reject if no response within configured window

### Week 8: Validation & Polish

**Task 8.1 — Multi-Asset Backtest**
- Run full backtest across all 5 assets with new engine
- Verify results match single-asset Phase 1 results for XAUUSD
- Generate regime attribution reports per asset

**Task 8.2 — Test Coverage Push**
- Write tests for Telegram notifier (mock bot API)
- Write tests for multi-asset engine
- Achieve ≥ 70% coverage

### Phase 2 Exit Criteria
- System can concurrently paper trade all 5 configured assets
- Telegram notifications send on signal + trade events
- Human-in-loop works via both CLI and Telegram
- Multi-asset backtest generates per-asset and aggregate reports
- Test coverage ≥ 70%
- No known critical bugs (TD-01 through TD-12 all resolved)

---

## Phase 3: Live Trading
**Duration:** 4 weeks  
**Goal:** Deploy live execution on CoinDCX with full safety controls

### Week 9: CoinDCX Live Broker

**Task 9.1 — CoinDCX Broker Implementation**
- Implement `src/execution/brokers/coindcx_broker.py`
- Authentication with API key + HMAC-SHA256 signing
- Place market order
- Query order status
- Cancel order
- Get account balance

**Task 9.2 — Order Reconciliation**
- Mechanism to reconcile in-memory order state with exchange state on startup
- Handle partial fills
- Handle network errors with retry/backoff

### Week 10: Live Mode Engine

**Task 10.1 — Live Run Mode**
- Implement `src/engine/run_modes/live_mode.py`
- Polling loop at configured interval
- Reconnect on disconnect
- Graceful shutdown on SIGTERM

**Task 10.2 — Kill Switch**
- Emergency stop command via Telegram: "STOP ALL" closes all open positions
- Circuit breaker: if portfolio drawdown exceeds hard limit, close all and halt

### Week 11: Operational Hardening

**Task 11.1 — Logging & Alerting**
- All trades persisted to SQLite before order is placed (idempotency)
- Error alerts via Telegram for any unhandled exception
- Daily reconciliation report

**Task 11.2 — Paper-to-Live Comparison**
- Run paper and live in parallel for 1 week
- Compare fill prices vs paper expected prices
- Document slippage observations

### Week 12: Staged Go-Live

**Task 12.1 — Staged Deployment**
- Start with BTC/USDT only (most liquid, smallest spread)
- Single position at a time for first week
- Gradually enable ETH, SOL, DOGE, XAUUSD

### Phase 3 Exit Criteria
- Live trades executing on CoinDCX without errors for 5+ consecutive trading days
- Telegram kill switch tested and confirmed working
- Slippage documented and accounted for in risk calculations
- All trades logged to SQLite with no gaps

---

## Phase 4: Analytics & Operations
**Duration:** 4 weeks  
**Goal:** Production-grade monitoring, reporting, and strategy optimization

### Milestones

**Task 4.1 — Analytics Layer Completion**
- Sharpe, Sortino, Calmar ratios
- Monthly/weekly performance breakdown
- Per-asset attribution report
- Regime performance breakdown (trending vs ranging)

**Task 4.2 — Daily Reporting**
- Automated daily Telegram summary (sent at configurable UTC hour)
- Weekly performance summary on Sundays

**Task 4.3 — Parameter Sensitivity Analysis**
- Grid search over key strategy parameters (EMA periods, ATR multipliers, confluence threshold)
- Results logged per run with metadata for comparison

**Task 4.4 — Monitoring**
- Heartbeat message every N hours confirming system is alive
- Latency monitoring for data fetches and order placements

---

## Phase 5: Advanced Features (Post Phase 4)
**Duration:** Ongoing

### Candidate Features (prioritized by value)

| Feature | Description | Effort |
|---------|-------------|--------|
| Strategy 2 | Mean-reversion RSI + Bollinger Band strategy | Medium |
| Multi-strategy portfolio | Run 2+ strategies simultaneously, manage combined risk | High |
| TradingView webhook | Receive signals from TradingView Pine Script alerts | Medium |
| Web dashboard | Lightweight Flask/Streamlit dashboard for portfolio monitoring | High |
| Walk-forward optimization | Automated parameter optimization within walk-forward | High |
| MT5 broker integration | Live XAUUSD trading via MetaTrader 5 | Medium |
| Additional assets | Add more crypto pairs or forex | Low |

---

## Resource Requirements

| Phase | Estimated Dev Days | Dependencies |
|-------|-------------------|--------------|
| Phase 0 | 3 days | None |
| Phase 1 | 15 days | Phase 0 complete |
| Phase 2 | 20 days | Phase 1 complete, CoinDCX API access, Telegram bot created |
| Phase 3 | 20 days | Phase 2 complete, CoinDCX account with live API access |
| Phase 4 | 20 days | Phase 3 complete, 1+ month of live trade data |
| Phase 5 | TBD | Phase 4 complete |

**Total to live trading: ~58 developer-days (~12 weeks at 5 days/week)**

---

## Risk Register

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| CoinDCX API rate limits affect data quality | Medium | High | Implement caching + retry logic |
| Yahoo Finance data gaps for crypto | N/A | — | Crypto uses CoinDCX provider |
| Telegram bot blocked/rate-limited | Low | Medium | Fallback to CLI mode |
| Live order fails silently | Low | Critical | Order reconciliation loop + alerts |
| Strategy degrades in live regime | Medium | High | Walk-forward gates live deployment |
| Python package breaking change | Low | Medium | Pin all dependencies in requirements.txt |

---

*End of Roadmap*
