# Technical Debt Priority Analysis
**Product:** AlgoEdge Trading Platform  
**Date:** 2026-06-04  
**Source:** Full re-evaluation of all 23 items in TECHNICAL_DEBT.md  
**Method:** Priority scored on: (Severity × Likelihood of Impact) + Blocking Effect on next phase

---

## Priority Classification

| Level | Label | Meaning |
|-------|-------|---------|
| P0 | Critical | Silent failure or security risk — fix before any other work |
| P1 | High | Blocks phase goals or causes incorrect runtime behavior |
| P2 | Medium | Creates maintenance or scalability burden |
| P3 | Low | Code quality, style, cosmetic correctness |

---

## P0 — Critical (Fix Immediately, Before Any Development)

---

### TD-16 — No `.gitignore`
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-16 |
| **Severity** | Medium (originally) → **P0 in context** |
| **Description** | No `.gitignore` exists. The first `git init` + `git add -A` would commit `.venv/` (~200MB), `logs/`, `data_cache/`, `.DS_Store`, and any future `.env` secrets file. |
| **Impact** | Committing `.venv/` bloats the repository permanently. Committing `.env` exposes API keys in git history forever — cannot be safely removed without rewriting history. |
| **Risk if unresolved** | **CRITICAL** — A single `git add -A` without `.gitignore` in place could leak credentials into version history. Even if the file is later added to `.gitignore`, the secret remains in git history and must be treated as compromised. |
| **Estimated effort** | 10 minutes |
| **Recommended fix phase** | Phase 1A — first action, before `git init` |
| **Dependencies** | None — this must exist before git is initialized |
| **Status** | ✅ ALREADY CREATED — `.gitignore` written in previous session |

---

### TD-05 — No Secrets Management
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-05 |
| **Severity** | Critical |
| **Description** | `config/settings.py` uses hardcoded dataclass defaults with no mechanism to load credentials from environment variables. There is no `.env` loading, no `python-dotenv`, and no secrets abstraction. Adding a Telegram token or CoinDCX API key would require hardcoding them into source code. |
| **Impact** | Any attempt to implement Telegram (Phase 2) or CoinDCX live trading (Phase 3) without this in place creates a high risk of accidentally committing credentials. |
| **Risk if unresolved** | Credentials committed to git history = permanent exposure. Even if removed from latest code, they remain in `git log`. All affected credentials must be rotated. |
| **Estimated effort** | 2–3 hours (add `python-dotenv`, create `config/loader.py`, update `settings.py` to read from env) |
| **Recommended fix phase** | Phase 1A (infrastructure) — `.env.example` already created; loader implementation in Phase 1C |
| **Dependencies** | TD-16 (`.gitignore` must exist first so `.env` is never committed) |
| **Status** | `.env.example` created. Loader implementation pending Phase 1C. |

---

### TD-11 — `RiskManager.update_balance()` Never Called in Live Loop
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-11 |
| **Severity** | High (originally) → **P0 operationally** |
| **Description** | `RiskManager.update_balance()` is never called anywhere in `TradingSystem.run_once()`. `peak_balance` stays at `0.0` permanently. All drawdown calculations return `0%`. The `max_drawdown_percent` protection rule **never fires**. |
| **Impact** | The system will continue trading through unlimited drawdown. If the account loses 50%, the risk manager says "can trade: True" and keeps trading. This is a **silent safety failure** — no error is raised, the system appears to work correctly, but a core protection is permanently disabled. |
| **Risk if unresolved** | Running live or paper trading with this bug means the drawdown circuit breaker does not exist. Any strategy in a losing streak will not be stopped. Financial loss beyond the configured limit is possible. |
| **Estimated effort** | 15 minutes — 2 lines in `trading_system.py` |
| **Recommended fix phase** | Phase 1C — Critical Bug Fixes |
| **Dependencies** | None — standalone fix |

---

### TD-06 — `get_equity()` Always Returns Wrong Value
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-06 |
| **Severity** | Critical |
| **Description** | `PaperBroker.get_equity()` calculates unrealized PnL as `(order.entry_price - order.entry_price) * position_size` — the same price subtracted from itself. Result is always zero. Every call to `get_equity()` returns the same value as `get_balance()`. |
| **Impact** | Any feature that depends on real-time equity (portfolio risk checks, drawdown tracking while trades are open, performance analytics) will operate on incorrect values. The Portfolio layer planned for Phase 2 would inherit this bug. |
| **Risk if unresolved** | Portfolio-level risk management built on top of this will silently underestimate exposure. A position could be deeply underwater while the system reports correct equity. |
| **Estimated effort** | 30 minutes — fix the formula, add `current_price` parameter |
| **Recommended fix phase** | Phase 1C — Critical Bug Fixes |
| **Dependencies** | None — standalone fix |

---

## P1 — High (Fix During Phase 1 Foundation Refactor)

---

### TD-07 — Zero Test Coverage
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-07 |
| **Severity** | High |
| **Description** | Not a single test file exists in the entire repository. 44 Python files, ~4,000 lines of code, zero tests. |
| **Impact** | Every migration step in Phase 1 is unverified. A bug introduced during refactoring will not be caught until it causes a wrong trade signal, an incorrect position size, or a missed risk guard rejection — all of which have financial consequences. |
| **Risk if unresolved** | Without tests, Phase 1 migration is a manual, error-prone process. Any regression is invisible until it manifests at runtime. The confidence required to enable live trading cannot be established without a test suite. |
| **Estimated effort** | 3–5 days (unit tests for all core modules, integration test for backtest engine) |
| **Recommended fix phase** | Phase 1 — written alongside each module migration |
| **Dependencies** | Modules must be migrated to `src/` before tests are written against the new structure |

---

### TD-12 — Walk-Forward `_run_segment` Fragile `self.current_config` Reference
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-12 |
| **Severity** | High |
| **Description** | `WalkForwardEvaluator._run_segment()` uses `self.current_config` which is only set inside `run()` before the call. If `_run_segment()` is ever called directly (e.g. from a test), it raises `AttributeError: 'WalkForwardEvaluator' object has no attribute 'current_config'`. |
| **Impact** | Makes the walk-forward evaluator untestable in isolation. Any test that calls `_run_segment` directly will fail with a misleading error. Fragile design that masks intent. |
| **Risk if unresolved** | When writing tests (TD-07), this will block unit testing of `_run_segment`. The bug will surface the moment test coverage work begins. |
| **Estimated effort** | 30 minutes — pass `WalkForwardConfig` as a parameter to `_run_segment` |
| **Recommended fix phase** | Phase 1C — fix before test suite is written |
| **Dependencies** | TD-07 (surfaced by test work) |

---

### TD-09 — CSV-Only Logging
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-09 |
| **Severity** | High |
| **Description** | All trade and signal records are written to CSV files only. CSV files are not queryable, not atomic (vulnerable to corruption on mid-write crash), and cannot support analytics queries. |
| **Impact** | No SQL-based performance analytics. No reliable audit trail. If the system crashes mid-write, the CSV can become malformed and unreadable. The analytics layer planned for Phase 4 cannot be built on CSV. |
| **Risk if unresolved** | As trade volume grows, CSV-based analytics becomes unworkable. Crash corruption means trade history can be lost. Portfolio reconciliation on restart is impossible without a reliable persistent store. |
| **Estimated effort** | 1–2 days (SQLite schema, connection manager, update TradeLogger to dual-write CSV + SQLite) |
| **Recommended fix phase** | Phase 1 (alongside logging_ module migration) |
| **Dependencies** | TD-16 (`.gitignore` must exclude `.db` files) |

---

### TD-17 — Unpinned Dependency Versions
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-17 |
| **Severity** | Medium (originally) → **P1 in context** |
| **Description** | `requirements.txt` uses `>=` ranges. `pandas>=2.0.0` could resolve to pandas 3.x on a fresh install, silently breaking the codebase. `python-telegram-bot>=20.0` similarly could install v22+ with breaking API changes. |
| **Impact** | Any developer or deployment environment that runs `pip install -r requirements.txt` may get different package versions than the one the code was written against. Silent breaking changes are the most dangerous kind. |
| **Risk if unresolved** | A new machine setup or CI pipeline install could produce a broken environment with no indication of why. Live trading deployment on a VPS with different resolved versions could behave differently from development. |
| **Estimated effort** | 1 hour — run `pip freeze` in current `.venv`, extract exact versions, pin in `requirements.txt` |
| **Recommended fix phase** | Phase 1A (infrastructure) — must be done before any new developer sets up the project |
| **Dependencies** | TD-16 (`.gitignore` should exclude `pip-lock` artifacts) |

---

### TD-13 — `BacktestConfig` and `ValidationConfig` Re-declared Locally
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-13 |
| **Severity** | Medium (originally) → **P1 operationally** |
| **Description** | `backtest.py` and `validation.py` each define a local wrapper dataclass that holds the four config objects. If the config signature changes (e.g. adding `AssetConfig` in Phase 1), both scripts must be updated independently — a guaranteed maintenance debt multiplier. |
| **Impact** | Any config schema change requires edits in three places. The local definitions will drift out of sync with the real config module. |
| **Risk if unresolved** | During Phase 1 config refactoring, forgetting to update one of the local re-declarations causes a silent mismatch. The backtest runs with the old config shape while the main system uses the new one. |
| **Estimated effort** | 1 hour — create `EngineConfig` in `config/` and update both scripts |
| **Recommended fix phase** | Phase 1 (config layer migration) |
| **Dependencies** | TD-03 (config refactor adds AssetConfig — do together) |

---

### TD-14 — Late Import Inside Method Body
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-14 |
| **Severity** | Medium |
| **Description** | `from indicators.momentum import calculate_directional_confluence_score` is inside `SignalGenerator.generate_signal()` — executed on every single call. This is a Python anti-pattern: hides the dependency from static analysis tools, breaks IDE auto-complete, and adds a small but repeated import resolution cost. |
| **Impact** | `mypy` and `ruff` cannot trace this import. IDEs show no dependency. Every call to `generate_signal()` re-evaluates the import statement (Python caches it internally, but the lookup still occurs). |
| **Risk if unresolved** | When tests are written (TD-07), mocking this import at the module level will silently fail because the import is inside the method — requiring a less clean mock path. Creates subtle test maintenance burden. |
| **Estimated effort** | 5 minutes — move to top of file |
| **Recommended fix phase** | Phase 1C — small fix, do alongside TD-11 and TD-06 |
| **Dependencies** | None |

---

### TD-21 — `print()` Used for All Logging
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-21 |
| **Severity** | Low (originally) → **P1 operationally** |
| **Description** | Every status update, error, and diagnostic message uses `print()`. No log levels, no timestamps, no file output, and no way to suppress output during testing. |
| **Impact** | Test output is polluted with print statements, making test failures hard to read. Cannot set `LOG_LEVEL=WARNING` to silence routine output in production. Cannot write logs to file without redirecting stdout. No timestamps on any message. |
| **Risk if unresolved** | During live trading, diagnosing a problem requires sifting through stdout with no timestamps or severity levels. When tests are added, every test run dumps hundreds of lines of print output unless manually suppressed with `capsys`. |
| **Estimated effort** | 3–4 hours — replace all `print()` with `logging.info/warning/error()`, add `logging.basicConfig()` to entry points |
| **Recommended fix phase** | Phase 1 (migrate alongside each module) |
| **Dependencies** | TD-07 (urgency increases once tests exist) |

---

## P2 — Medium (Fix During Phase 1–2 Migration)

---

### TD-02 — Single Data Source (Yahoo Finance Only)
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-02 |
| **Severity** | Critical (for multi-asset) |
| **Description** | All data comes from Yahoo Finance via `yfinance`. Crypto assets (BTC, ETH, SOL, DOGE) are not available through this provider. |
| **Impact** | Multi-asset support is blocked until a crypto data provider exists. The entire Phase 2 goal cannot be achieved without this. |
| **Risk if unresolved** | Phase 2 cannot start without it. Delaying this delays live trading by at least one full phase. |
| **Estimated effort** | 2–3 days (DataSource ABC + CoinDCX provider implementation + integration test) |
| **Recommended fix phase** | Phase 2 — first task |
| **Dependencies** | TD-05 (CoinDCX API key must come from env var), TD-16 (`.gitignore` must exclude API key files) |

---

### TD-03 — Symbol Hardcoded Everywhere
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-03 |
| **Severity** | Critical (for multi-asset) |
| **Description** | `symbol="GC=F"` and `symbol="XAUUSD"` are hardcoded in `trading_system.py`, `backtest.py`, `walk_forward.py`, `validation.py`, and `config/settings.py` defaults. |
| **Impact** | Cannot trade any second asset without modifying source code — a configuration concern has leaked into implementation. |
| **Risk if unresolved** | Multi-asset Phase 2 is impossible. Even running a second backtest for BTC requires code changes. |
| **Estimated effort** | 1 day (add `AssetConfig` dataclass, asset registry, update engine to iterate) |
| **Recommended fix phase** | Phase 1 (config layer) — partial fix; Phase 2 (engine) — full fix |
| **Dependencies** | TD-13 (config wrapper refactor should happen at the same time) |

---

### TD-04 — No Telegram Notifier Implementation
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-04 |
| **Severity** | Critical (for stated requirements) |
| **Description** | `TelegramNotifier` does not exist. `EXAMPLES.md` shows a stub, `README.md` references it, but no implementation is present. |
| **Impact** | Real-time signal alerts and human-in-loop approval via Telegram are stated product requirements. Without this, the system is CLI-only — not usable when away from terminal. |
| **Risk if unresolved** | Live trading without Telegram means no remote monitoring, no kill switch, no trade notifications. Operator must stay at the terminal. |
| **Estimated effort** | 1–2 days (implement `TelegramNotifier`, add inline approval buttons, daily summary) |
| **Recommended fix phase** | Phase 2 |
| **Dependencies** | TD-05 (token from env var), TD-01 (Broker ABC for kill switch integration) |

---

### TD-08 — Synchronous Single-Threaded Architecture
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-08 |
| **Severity** | High |
| **Description** | `TradingSystem.run_once()` handles one asset in one blocking synchronous cycle. Adequate for 15m timeframes and ≤5 assets, but incompatible with real-time SL/TP monitoring across multiple positions. |
| **Impact** | Cannot monitor open positions between 15-minute bars. If a position hits SL at minute 7 of a 15-minute bar, the system won't detect it until the next cycle. |
| **Risk if unresolved** | Positions can move through SL/TP levels between cycles without being closed. Unacceptable for live trading. |
| **Estimated effort** | 3–5 days (synchronous multi-asset loop for Phase 2; async/threading for Phase 3) |
| **Recommended fix phase** | Phase 2 (sync multi-asset), Phase 3 (async if needed) |
| **Dependencies** | TD-10 (portfolio risk needed before multi-asset loop) |

---

### TD-10 — No Portfolio-Level Risk
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-10 |
| **Severity** | High |
| **Description** | Risk is per-trade only. No check on total open positions across assets, no aggregate capital-at-risk limit, no portfolio-level drawdown tracking. |
| **Impact** | With 5 assets, the system could open 5 simultaneous positions each at 2% risk = 10% of capital at risk simultaneously, with no safeguard. |
| **Risk if unresolved** | Multi-asset live trading without portfolio-level risk is dangerous. Correlated assets (BTC/ETH) moving against all positions simultaneously could cause outsized drawdown. |
| **Estimated effort** | 1–2 days |
| **Recommended fix phase** | Phase 2 (required before multi-asset paper trading goes live) |
| **Dependencies** | TD-08 (multi-asset loop must exist first), Portfolio layer (Phase 2) |

---

### TD-15 — Overlapping Params in `RiskConfig` and `StrategyConfig`
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-15 |
| **Severity** | Medium |
| **Description** | `atr_multiplier_sl` and `atr_multiplier_tp` exist in both `RiskConfig` and `StrategyConfig` with identical defaults. `risk_manager.py` never reads its copies. |
| **Impact** | If a developer changes `RiskConfig.atr_multiplier_sl` expecting it to affect position sizing, nothing happens — the strategy reads from `StrategyConfig`. Confusing and misleading. |
| **Risk if unresolved** | Silent misconfiguration. A risk tuning change has no effect, giving false confidence that risk parameters were updated. |
| **Estimated effort** | 30 minutes — remove dead fields from `RiskConfig` |
| **Recommended fix phase** | Phase 1 (config migration) |
| **Dependencies** | TD-13 (config refactor — do together) |

---

### TD-18 — `trade_logging` Package Name
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-18 |
| **Severity** | Medium |
| **Description** | Package named `trade_logging` to avoid collision with Python's `logging` stdlib. Convention for such packages is to use a trailing underscore: `logging_`. |
| **Impact** | Low immediate impact — the name works. Becomes a consistency issue during migration to `src/` structure. |
| **Risk if unresolved** | Minor confusion for new developers. No runtime risk. |
| **Estimated effort** | 30 minutes (rename during `src/` migration, update all imports) |
| **Recommended fix phase** | Phase 1 (during logging module migration) |
| **Dependencies** | None |

---

### TD-19 — CLI Notifier Blocks Event Loop
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-19 |
| **Severity** | Medium |
| **Description** | `CLINotifier.get_user_response()` calls `input()` which blocks the calling thread indefinitely. Incompatible with a multi-asset monitoring loop. |
| **Impact** | In Phase 2, the engine iterates over multiple assets. If XAUUSD generates a signal and `input()` blocks waiting for approval, BTC/ETH/SOL/DOGE are frozen until the user responds. |
| **Risk if unresolved** | Multi-asset paper trading with CLI approval is unworkable. Forces Telegram as the only viable approval channel for Phase 2+. |
| **Estimated effort** | 1 day (move CLI to separate thread, or deprecate in favour of Telegram for Phase 2) |
| **Recommended fix phase** | Phase 2 |
| **Dependencies** | TD-04 (Telegram notifier needed as replacement) |

---

### TD-01 — No Live Exchange Connectors
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-01 |
| **Severity** | Critical (for live trading) |
| **Description** | Only `PaperBroker` exists. No `Broker` ABC, no `CoinDCXBroker`, no MT5 connector. |
| **Impact** | Live trading is impossible. The platform is paper-only until this is resolved. |
| **Risk if unresolved** | Phase 3 goal (live trading) is completely blocked. |
| **Estimated effort** | 3–5 days (Broker ABC + CoinDCX REST implementation + order reconciliation) |
| **Recommended fix phase** | Phase 3 |
| **Dependencies** | TD-05 (API key from env), TD-02 (data provider must exist), TD-04 (Telegram kill switch) |

---

## P3 — Low (Fix Opportunistically During Migration)

---

### TD-20 — Missing Return Type Annotations
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-20 |
| **Severity** | Low |
| **Description** | Several public functions missing return type annotations: `BacktestEngine.run()` → `Dict`, `TradingSystem.fetch_market_data()` → `pd.DataFrame`, `RiskManager.get_risk_metrics()` → `RiskMetrics`. |
| **Impact** | IDE auto-complete is degraded. `mypy` cannot verify these function call sites. No runtime impact. |
| **Risk if unresolved** | Low. Becomes more important as codebase grows and type safety expectations rise. |
| **Estimated effort** | 2 hours (add annotations throughout during migration) |
| **Recommended fix phase** | Phase 1 (add as each module is migrated — no separate task needed) |
| **Dependencies** | None |

---

### TD-22 — Incorrect `pnl_percent` Denominator
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-22 |
| **Severity** | Low |
| **Description** | `pnl_percent = (pnl / (entry_price * position_size)) * 100` uses notional value as denominator. For leveraged instruments this understates percentage PnL by the leverage multiple. |
| **Impact** | Reported `pnl_percent` in trade logs is misleading for leveraged positions. Analytics that use this field (e.g. comparing % winners vs % losers) will be distorted. |
| **Risk if unresolved** | Misleading performance reports. No trading logic uses `pnl_percent` for decisions — only for display. No financial safety risk. |
| **Estimated effort** | 30 minutes (update formula, add `risk_amount` parameter to `close_order`) |
| **Recommended fix phase** | Phase 2 (when analytics layer is built) |
| **Dependencies** | TD-09 (SQLite logging — analytics layer depends on accurate stored values) |

---

### TD-23 — `TradeSignal.__str__` Fixed-Width Formatting
| Field | Detail |
|-------|--------|
| **Debt ID** | TD-23 |
| **Severity** | Low |
| **Description** | Box-drawing format uses `{value:40}` padding. Strings exceeding the width break the box border visually. |
| **Impact** | Display-only issue. Long reasoning strings render incorrectly in terminal. No logic impact. |
| **Risk if unresolved** | None to trading logic. Minor UX degradation when reasoning is verbose. |
| **Estimated effort** | 30 minutes |
| **Recommended fix phase** | Phase 2 (when Telegram notifier replaces CLI display) |
| **Dependencies** | TD-04 (Telegram notifier makes this less relevant for terminal display) |

---

## Final Recommended Fix Order

The order below is sequenced to: (1) establish safety before touching anything, (2) fix correctness bugs before adding features, (3) resolve blockers before their dependents.

```
PHASE 1A — Repository Safety (Do before any code work)
─────────────────────────────────────────────────────
 1. TD-16  .gitignore               ✅ DONE — already created
 2. TD-17  Pin requirements.txt     (10 min) — run pip freeze, update file
 3. TD-05  .env.example             ✅ DONE — already created (loader pending)

PHASE 1B — Repository Cleanup (File removals and migrations)
─────────────────────────────────────────────────────────────
    [No debt items — cleanup tasks are in CLEANUP_PLAN.md]

PHASE 1C — Critical Bug Fixes (Before any feature development)
───────────────────────────────────────────────────────────────
 4. TD-11  update_balance() not called      (15 min) — 2 lines in trading_system.py
 5. TD-06  get_equity() broken              (30 min) — fix formula in paper_broker.py
 6. TD-14  Late import in method body       (5 min)  — move to top of signal_generator.py
 7. TD-12  WalkForward fragile config ref   (30 min) — pass config as parameter

PHASE 1 — Foundation Refactor (During src/ migration)
──────────────────────────────────────────────────────
 8. TD-13  Local config re-declarations     (1 hr)   — create EngineConfig wrapper
 9. TD-15  Duplicate ATR params in configs  (30 min) — remove from RiskConfig
10. TD-18  trade_logging → logging_         (30 min) — rename during migration
11. TD-21  print() → logging module         (3-4 hrs) — replace throughout
12. TD-20  Missing return type annotations  (2 hrs)  — add during migration
13. TD-09  CSV → SQLite logging             (1-2 days) — add db.py
14. TD-07  Zero test coverage               (3-5 days) — write tests per module

PHASE 2 — Multi-Asset + Telegram
──────────────────────────────────
15. TD-03  Symbol hardcoded                 (1 day)  — AssetConfig + registry
16. TD-02  Yahoo Finance only               (2-3 days) — DataSource ABC + CoinDCX
17. TD-04  No Telegram notifier             (1-2 days) — implement TelegramNotifier
18. TD-10  No portfolio-level risk          (1-2 days) — portfolio_risk.py
19. TD-08  Synchronous architecture         (3-5 days) — sync multi-asset loop
20. TD-19  CLI blocks event loop            (1 day)  — thread or deprecate
21. TD-22  pnl_percent denominator          (30 min) — fix formula

PHASE 3 — Live Trading
───────────────────────
22. TD-01  No live exchange connectors      (3-5 days) — CoinDCXBroker
23. TD-23  Signal formatting breaks         (30 min) — low priority, fix with Telegram
```

---

## Effort and Risk Summary Table

| ID | Priority | Effort | Risk if Skipped | Fix Phase |
|----|----------|--------|----------------|-----------|
| TD-16 | P0 | 10 min | Critical — secret exposure in git | 1A ✅ |
| TD-05 | P0 | 2–3 hrs | Critical — credentials hardcoded | 1A/1C |
| TD-11 | P0 | 15 min | Critical — drawdown protection silent | 1C |
| TD-06 | P0 | 30 min | Critical — equity tracking broken | 1C |
| TD-17 | P1 | 1 hr | High — silent version mismatch | 1A |
| TD-07 | P1 | 3–5 days | High — all changes unverified | 1 |
| TD-12 | P1 | 30 min | High — tests impossible to write | 1C |
| TD-09 | P1 | 1–2 days | High — data loss on crash | 1 |
| TD-13 | P1 | 1 hr | High — config drift | 1 |
| TD-14 | P1 | 5 min | Medium — hidden dep, test friction | 1C |
| TD-21 | P1 | 3–4 hrs | Medium — no ops visibility | 1 |
| TD-02 | P2 | 2–3 days | Critical — Phase 2 blocked | 2 |
| TD-03 | P2 | 1 day | Critical — Phase 2 blocked | 1/2 |
| TD-04 | P2 | 1–2 days | High — no remote monitoring | 2 |
| TD-08 | P2 | 3–5 days | High — positions miss SL/TP | 2/3 |
| TD-10 | P2 | 1–2 days | High — over-exposure risk | 2 |
| TD-15 | P2 | 30 min | Medium — silent misconfiguration | 1 |
| TD-18 | P2 | 30 min | Low — naming confusion only | 1 |
| TD-19 | P2 | 1 day | Medium — Phase 2 UX broken | 2 |
| TD-01 | P2 | 3–5 days | Critical — Phase 3 blocked | 3 |
| TD-20 | P3 | 2 hrs | Low — IDE/type checker only | 1 |
| TD-22 | P3 | 30 min | Low — display error only | 2 |
| TD-23 | P3 | 30 min | None — cosmetic only | 2 |

**Total estimated effort to resolve all 23 items: ~28–38 developer-days**  
**P0 items only: ~3.5 hours — should be done in one sitting**

---

*Last updated: 2026-06-04*
