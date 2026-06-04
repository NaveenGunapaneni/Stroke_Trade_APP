# Technical Debt Report
**Product:** AlgoEdge Trading Platform (xauusd_phase1)  
**Date:** 2026-06-03  
**Source:** Full repository audit

---

## Debt Classification

- **Critical (C):** Blocks live trading or causes incorrect results
- **High (H):** Degrades reliability, scalability, or maintainability significantly
- **Medium (M):** Creates maintenance burden or limits extensibility
- **Low (L):** Code quality, style, minor correctness issues

---

## Critical Debt

### TD-01 — No Live Exchange Connectors
**Severity:** Critical  
**Location:** `execution/`  
**Description:** The execution layer has only a `PaperBroker`. There is no `Broker` abstract interface and no implementation for any live exchange. The system cannot place real orders.  
**Fix:** Create `Broker` ABC, implement `CoinDCXBroker`. See `ARCHITECTURE.md §3.5`.  
**Phase:** Phase 3

---

### TD-02 — Single Data Source (Yahoo Finance Only)
**Severity:** Critical  
**Location:** `data/data_fetch.py`  
**Description:** All data fetching goes through Yahoo Finance (`yfinance`). This provider does not support crypto assets (BTC, ETH, SOL, DOGE). Expanding to crypto requires a completely new data layer.  
**Fix:** Create `DataSource` ABC, implement `CoinDCXProvider`. See `ARCHITECTURE.md §3.1`.  
**Phase:** Phase 2

---

### TD-03 — Symbol Hardcoded to `GC=F` and `XAUUSD`
**Severity:** Critical  
**Location:** `config/settings.py` (ExecutionConfig default), `trading_system.py` (fetch call), `backtest.py`, `walk_forward.py`, `validation.py`  
**Description:** Every entry point passes `symbol="GC=F"` and every config defaults to `symbol="XAUUSD"`. Adding a second asset requires code changes, not configuration changes.  
**Fix:** Add `AssetConfig` dataclass and asset registry. Engine iterates over configured assets.  
**Phase:** Phase 1 (config refactor) + Phase 2 (engine)

---

### TD-04 — No Telegram Notifier Implementation
**Severity:** Critical (for stated requirements)  
**Location:** `notifications/`  
**Description:** The `Notifier` ABC is defined and `CLINotifier` works, but `TelegramNotifier` is referenced in `README.md` and `EXAMPLES.md` as an "extension point" — it does not exist. Telegram notifications are a stated requirement.  
**Fix:** Implement `TelegramNotifier` using `python-telegram-bot`.  
**Phase:** Phase 2

---

### TD-05 — No Secrets Management
**Severity:** Critical  
**Location:** `config/settings.py`, no `.env` support  
**Description:** The config module uses hardcoded dataclass defaults with no mechanism to load credentials from environment variables. Adding a Telegram token or CoinDCX API key would require hardcoding them into settings.py — a security violation.  
**Fix:** Add `python-dotenv`, `loader.py` that reads env vars. Never store credentials in code.  
**Phase:** Phase 0 (infrastructure)

---

### TD-06 — `get_equity()` Always Returns Wrong Value
**Severity:** Critical  
**Location:** `execution/paper_broker.py`, `get_equity()` method  
**Description:** The unrealized PnL calculation subtracts `order.entry_price - order.entry_price` which is always zero. Equity tracking is therefore broken — it never reflects open position value.  
**Code:**
```python
# WRONG — both sides use entry_price
unrealized_pnl += (order.entry_price - order.entry_price) * order.position_size
```
**Fix:** Store `current_price` or pass it as a parameter. For paper broker: `(current_price - entry_price) * size`.  
**Phase:** Phase 1

---

## High Debt

### TD-07 — Zero Test Coverage
**Severity:** High  
**Location:** Entire codebase  
**Description:** Not a single test file exists. Every refactoring step is unverified. Regression bugs will be invisible.  
**Fix:** Write unit tests for all core modules, integration test for backtest engine. Target ≥ 70% coverage.  
**Phase:** Phase 1 (alongside each migration task)

---

### TD-08 — Synchronous Single-Threaded Architecture
**Severity:** High  
**Location:** `trading_system.py`  
**Description:** The current `TradingSystem.run_once()` handles one asset in one synchronous cycle. Monitoring 5 assets simultaneously on 15m timeframes is feasible synchronously, but monitoring open positions for SL/TP on intraday moves is not — it requires either async I/O or a separate monitoring thread.  
**Fix:** For Phase 2: synchronous loop over assets (acceptable for 15m+). For Phase 3+: use `asyncio` or a dedicated monitoring process.  
**Phase:** Phase 2 (sync multi-asset), Phase 3 (async consideration)

---

### TD-09 — CSV-Only Logging
**Severity:** High  
**Location:** `trade_logging/trade_logger.py`  
**Description:** All trade and signal records go to CSV files. CSV cannot be queried, is slow to join, and is vulnerable to corruption on mid-write crashes.  
**Fix:** Add SQLite backend via `src/logging_/db.py`. Keep CSV export as a secondary format for compatibility.  
**Phase:** Phase 1

---

### TD-10 — No Portfolio-Level Risk
**Severity:** High  
**Location:** `risk/`  
**Description:** Risk is enforced per-trade only. There is no check for: (a) total number of open positions across assets, (b) aggregate capital at risk across all open trades, (c) portfolio-level drawdown as opposed to per-asset drawdown.  
**Fix:** Implement `src/risk/portfolio_risk.py`.  
**Phase:** Phase 2

---

### TD-11 — `RiskManager.update_balance()` Never Called in Live Loop
**Severity:** High  
**Location:** `trading_system.py`  
**Description:** `RiskManager` tracks drawdown relative to `peak_balance`, but `update_balance()` is never called in `TradingSystem.run_once()`. The `risk_manager` used in live trading always sees `peak_balance=0.0`, making all drawdown calculations return 0%, and `can_trade` never triggers the drawdown protection rule.  
**Fix:** Call `self.risk_manager.update_balance(self.broker.get_balance())` at the start of each cycle, and after each trade closes.  
**Phase:** Phase 1 (bug fix)

---

### TD-12 — Walk-Forward `_run_segment` Premature `self.current_config` Reference
**Severity:** High  
**Location:** `validation/walk_forward/evaluator.py`, `_run_segment()` method  
**Description:** `_run_segment` calls `evaluate_window_status(result, min_trades=self.current_config.min_trades_per_test)` but `self.current_config` is only set at the top of `run()`. If `_run_segment` were called independently, it would raise `AttributeError`. The code works today because `run()` sets the attribute first, but it's a fragile dependency.  
**Fix:** Pass `WalkForwardConfig` as a parameter to `_run_segment` rather than relying on instance state.  
**Phase:** Phase 1

---

## Medium Debt

### TD-13 — `BacktestConfig` and `ValidationConfig` Re-declared Locally
**Severity:** Medium  
**Location:** `backtest.py` and `validation.py`  
**Description:** Both scripts define a local `BacktestConfig` / `ValidationConfig` dataclass that wraps the four global config objects. This is redundant — a single `EngineConfig` wrapper should live in `src/config/`.  
**Fix:** Create one `EngineConfig` wrapper in config module. Both scripts use it.  
**Phase:** Phase 1

---

### TD-14 — Late Import Inside Method Body
**Severity:** Medium  
**Location:** `strategy/signal_generator.py`, `generate_signal()` method  
**Description:** `from indicators.momentum import calculate_directional_confluence_score` is inside the method body. This is a Python anti-pattern that hides dependencies, makes imports harder to trace, and slightly impacts performance on every call.  
**Fix:** Move to module top-level import.  
**Phase:** Phase 1

---

### TD-15 — Overlapping Params in `RiskConfig` and `StrategyConfig`
**Severity:** Medium  
**Location:** `config/settings.py`  
**Description:** `atr_multiplier_sl` and `atr_multiplier_tp` appear in both `RiskConfig` and `StrategyConfig` with identical default values. The strategy uses the strategy version; the risk module doesn't actually use its copy at all (it's never read in `risk_manager.py`).  
**Fix:** Remove from `RiskConfig`. Single source of truth in `StrategyConfig`.  
**Phase:** Phase 1

---

### TD-16 — No `.gitignore`
**Severity:** Medium  
**Location:** Root  
**Description:** The `.venv/`, `logs/`, `data_cache/`, and `.DS_Store` would all be committed to git if the project were pushed. The `.venv` alone adds hundreds of MB.  
**Fix:** Create `.gitignore` immediately.  
**Phase:** Phase 0

---

### TD-17 — Unpinned Dependency Versions
**Severity:** Medium  
**Location:** `requirements.txt`  
**Description:** All packages use `>=` minimum version, not pinned versions. `pandas>=2.0.0` could install pandas 3.x if released, silently breaking the codebase.  
**Fix:** Pin all dependencies to exact versions (`==`). Use `requirements-dev.txt` for tools.  
**Phase:** Phase 0

---

### TD-18 — `trade_logging` Package Name
**Severity:** Medium  
**Location:** `trade_logging/`  
**Description:** The package is named `trade_logging` to avoid conflicting with Python's built-in `logging` module. The new name `logging_` (with underscore suffix) is clearer about intent and follows Python convention.  
**Fix:** Rename to `src/logging_/` during migration.  
**Phase:** Phase 1

---

### TD-19 — CLI Notifier Blocks Event Loop
**Severity:** Medium  
**Location:** `notifications/cli_notifier.py`  
**Description:** `get_user_response()` calls `input()` which blocks indefinitely. This is incompatible with any async or multi-asset monitoring loop.  
**Fix:** For Phase 2 multi-asset: move CLI approval to a separate thread or use Telegram as primary approval channel.  
**Phase:** Phase 2

---

## Low Debt

### TD-20 — Missing Return Type Annotations
**Severity:** Low  
**Location:** Various modules  
**Description:** Several functions lack return type annotations, which hinders IDE support and type checking. Examples: `BacktestEngine.run()`, `TradingSystem.fetch_market_data()`, `RiskManager.get_risk_metrics()`.  
**Fix:** Add type annotations during migration.  
**Phase:** Phase 1

---

### TD-21 — `print()` Used for All Logging
**Severity:** Low (but affects ops quality)  
**Location:** Throughout codebase — `trading_system.py`, `backtest.py`, `backtesting/backtest_engine.py`, etc.  
**Description:** `print()` provides no log levels, no file output, no timestamps, and cannot be disabled for testing. Production systems use the `logging` module.  
**Fix:** Replace all `print()` with `logging.info()`, `logging.warning()`, `logging.error()` with a configured `StreamHandler`.  
**Phase:** Phase 1

---

### TD-22 — Incorrect `pnl_percent` Denominator
**Severity:** Low  
**Location:** `execution/order_manager.py`, `close_order()` method  
**Description:** `pnl_percent = (pnl / (entry_price * position_size)) * 100`. For a leveraged instrument, the denominator should be the margin posted, not the notional value. For a 100:1 leveraged gold position, this understates percentage PnL by 100x.  
**Fix:** Accept a `margin_posted` parameter, or compute as `pnl / risk_amount * 100`.  
**Phase:** Phase 2

---

### TD-23 — `TradeSignal.__str__` Fixed-Width Formatting Breaks on Long Values
**Severity:** Low  
**Location:** `strategy/signal_generator.py`, `TradeSignal.__str__`  
**Description:** The box-drawing formatting uses fixed `{value:40}` padding. If `self.reasoning` exceeds 56 characters or direction exceeds 40 characters, the box border breaks.  
**Fix:** Wrap long fields to multiple lines, or use a proper table formatter.  
**Phase:** Phase 2

---

## Debt Resolution Timeline

| Phase | Debt Items Resolved |
|-------|-------------------|
| Phase 0 | TD-16, TD-17, TD-05 (env structure) |
| Phase 1 | TD-06, TD-07, TD-09, TD-11, TD-12, TD-13, TD-14, TD-15, TD-18, TD-20, TD-21 |
| Phase 2 | TD-02, TD-03, TD-04, TD-08 (partial), TD-10, TD-19, TD-22, TD-23 |
| Phase 3 | TD-01, TD-08 (full async if needed) |

**Total items: 23**  
**Critical: 6 | High: 6 | Medium: 7 | Low: 4**

---

## Refactoring Recommendations Summary

1. **Do now (before any new features):** Fix TD-11 (`update_balance` never called), TD-06 (`get_equity` broken), TD-16 (no `.gitignore`). These are correctness bugs, not cleanup.

2. **During Phase 1 migration:** The `risk_guard/` module is the highest-quality code in the repository — migrate it with minimal changes. The `backtesting/backtest_engine.py` and `validation/walk_forward/` are also high quality. Prioritize these as the backbone of the new platform.

3. **Design decision — don't over-engineer early:** The Phase 1 synchronous architecture is fine for 5 assets on 15m timeframes. Do not rewrite to async until you have a confirmed need (i.e., sub-minute timeframes or high-frequency monitoring requirements).

4. **Test-first for new code, test-alongside for migrated code:** Write tests as you migrate each module. The goal is 70% coverage at the end of Phase 1, not 100% before you start.

5. **One `requirements.txt` with pinned versions is non-negotiable for production.** The first live trade must happen with a fully locked dependency set.

---

*End of Technical Debt Report*
