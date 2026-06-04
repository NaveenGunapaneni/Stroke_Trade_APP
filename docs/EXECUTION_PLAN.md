# Execution Plan — Phases 1A, 1B, 1C
**Product:** AlgoEdge Trading Platform  
**Date:** 2026-06-04  
**Scope:** Repository safety, cleanup, and critical bug fixes  
**Status:** AWAITING APPROVAL — no actions taken yet

---

## Overview

```
Phase 1A — Repository Safety      ← Establish git + governance infra (no code changes)
     │
     ▼
Phase 1B — Repository Cleanup     ← Remove duplicates, migrate docs, clean root
     │
     ▼
Phase 1C — Critical Bug Fixes     ← Fix 4 correctness bugs before any feature work
     │
     ▼
Phase 1  — Foundation Refactor    ← (separate plan — begins after 1C approved)
```

All three phases are sequential. Phase 1B cannot start until Phase 1A is complete (git must exist before deletions). Phase 1C cannot start until Phase 1B is complete (clean baseline before bug fixes).

**Total estimated duration:** 2–3 days for a single developer.

---

## Phase 1A — Repository Safety

### Objective

Establish version control and project infrastructure so that every subsequent change is reversible, traceable, and protected from accidental secret exposure. No code is modified. No files are deleted. This phase creates the safety net for everything that follows.

---

### Tasks

#### Task 1A-1: Verify Git Installation
**Duration:** 2 minutes

```bash
git --version
# Expected: git version 2.x.x
# Confirmed installed: git version 2.50.1 (Apple Git-155)
```

**Status:** ✅ Already verified — git 2.50.1 is installed.

---

#### Task 1A-2: Configure Git Identity
**Duration:** 2 minutes

Git requires a user name and email before making commits. The global config is currently empty (no `~/.gitconfig` found).

```bash
git config --global user.name "Naveen Gunapaneni"
git config --global user.email "your@email.com"
git config --global init.defaultBranch main

# Verify
git config --global --list
```

**Note:** Replace `your@email.com` with the actual email address you want associated with commits.

---

#### Task 1A-3: Confirm `.gitignore` Is In Place
**Duration:** 1 minute

`.gitignore` was created in the previous session. Verify it exists and covers the critical patterns before `git init`.

```bash
cat /Users/naveengunapaneni/Desktop/xauusd_phase1/.gitignore | grep -E "\.venv|\.env$|data_cache|logs/"
# Must show all four patterns
```

**Status:** ✅ Already created — verified covers `.venv/`, `.env`, `data_cache/`, `logs/`.

---

#### Task 1A-4: Initialize Git Repository
**Duration:** 2 minutes

```bash
cd /Users/naveengunapaneni/Desktop/xauusd_phase1
git init
# Expected: Initialized empty Git repository in .../xauusd_phase1/.git/
```

---

#### Task 1A-5: Verify `.gitignore` Is Respected Before First Commit
**Duration:** 3 minutes

This is a critical safety check. Confirm that git does NOT see `.venv/`, `logs/`, `data_cache/`, or any `.env` file.

```bash
git status
# .venv/ must NOT appear in untracked files
# logs/ must NOT appear
# data_cache/ must NOT appear
# .env must NOT appear (only .env.example should appear)

# If .venv/ appears — STOP. Fix .gitignore before proceeding.
git check-ignore -v .venv/
# Expected: .gitignore:4:.venv/    .venv/
```

**If .venv/ or logs/ appear in `git status`:** Do not proceed. The `.gitignore` is not working. Debug before committing.

---

#### Task 1A-6: Pin Dependencies to Exact Versions
**Duration:** 30 minutes

Current `requirements.txt` uses `>=` ranges (TD-17). Before the first commit, capture the exact versions from the working `.venv`.

```bash
source .venv/bin/activate

# See what is currently installed
pip freeze | grep -E "pandas|numpy|yfinance|telegram"

# Update requirements.txt with exact versions
# Example output to use as template:
#   numpy==1.26.4
#   pandas==2.2.2
#   yfinance==0.2.54
#   python-telegram-bot==21.3

# Also create requirements-dev.txt
cat > requirements-dev.txt << 'DEVREQS'
pytest==8.2.2
pytest-cov==5.0.0
black==24.4.2
ruff==0.4.5
mypy==1.10.0
python-dotenv==1.0.1
DEVREQS
```

**Deliverable:** Updated `requirements.txt` with `==` pinned versions and new `requirements-dev.txt`.

---

#### Task 1A-7: Create `pyproject.toml`
**Duration:** 10 minutes

Provides tool configuration for black, ruff, mypy, and pytest in a single file.

```bash
# Create pyproject.toml at project root
# Content defined in docs/CLEANUP_PLAN.md §4.5
```

**Deliverable:** `pyproject.toml` at project root.

---

#### Task 1A-8: Stage and Create Baseline Snapshot Commit
**Duration:** 5 minutes

This commit is the permanent rollback point. It captures the full Phase 1 system exactly as delivered, before any cleanup or modification.

```bash
cd /Users/naveengunapaneni/Desktop/xauusd_phase1

# Stage all tracked files (gitignore already excludes .venv, logs, data_cache)
git add -A

# Verify staging — confirm .venv is NOT staged
git status
# Should show ~50 files staged, no .venv entries

# Create the snapshot commit
git commit -m "chore: Phase 1 complete snapshot — pre-cleanup baseline

Full XAUUSD semi-automated trading system as delivered.
44 Python files, ~4,000 lines of code.
This commit is the permanent rollback point before platform transformation.

Modules: config, data, indicators, strategy, risk, risk_guard,
         execution, notifications, trade_logging, backtesting,
         validation (walk-forward + in/out-of-sample)

Known issues: TD-06, TD-11 (documented in docs/TECHNICAL_DEBT.md)
See docs/REPOSITORY_AUDIT.md for full analysis."

# Tag the snapshot permanently
git tag -a v0.1.0-phase1-snapshot -m "Snapshot: Phase 1 complete state before cleanup and transformation"
```

---

#### Task 1A-9: Create `develop` Branch
**Duration:** 2 minutes

All work from this point happens on branches, never directly on `main`.

```bash
# Create develop integration branch
git checkout -b develop

# Verify
git branch
# Should show: * develop, main
```

---

### Deliverables — Phase 1A

| Deliverable | File/Action | Status |
|-------------|-------------|--------|
| `.gitignore` | Root `.gitignore` | ✅ Created |
| `.env.example` | Root `.env.example` | ✅ Created |
| Pinned `requirements.txt` | Root `requirements.txt` | ⏳ Pending Task 1A-6 |
| `requirements-dev.txt` | Root `requirements-dev.txt` | ⏳ Pending Task 1A-6 |
| `pyproject.toml` | Root `pyproject.toml` | ⏳ Pending Task 1A-7 |
| Git initialized | `.git/` directory exists | ⏳ Pending Task 1A-4 |
| Global git identity set | `~/.gitconfig` | ⏳ Pending Task 1A-2 |
| Baseline snapshot commit | `git log` shows commit | ⏳ Pending Task 1A-8 |
| Snapshot tag | `v0.1.0-phase1-snapshot` | ⏳ Pending Task 1A-8 |
| `develop` branch | `git branch` shows develop | ⏳ Pending Task 1A-9 |

---

### Validation Steps — Phase 1A

```bash
# V1: Git initialized
git log --oneline
# Expected: 1 commit — "chore: Phase 1 complete snapshot..."

# V2: Snapshot tag exists
git tag -l
# Expected: v0.1.0-phase1-snapshot

# V3: .venv not in git
git ls-files | grep ".venv"
# Expected: empty output

# V4: No secrets tracked
git ls-files | grep -E "\.env$|secrets|credentials"
# Expected: only .env.example (not .env)

# V5: Requirements pinned
grep ">=" requirements.txt
# Expected: empty output (all should be ==)

# V6: System still runs after infra changes
source .venv/bin/activate
python3 -c "from trading_system import TradingSystem; print('OK')"
python3 -c "from backtesting import BacktestEngine; print('OK')"
```

---

### Rollback Steps — Phase 1A

| Scenario | Action |
|----------|--------|
| Git init created but something wrong | `rm -rf .git` — completely reverses git init |
| Wrong files staged before commit | `git reset HEAD` — unstage everything |
| Bad first commit made | `git reset --hard HEAD~1` — remove the commit entirely |
| Dependency pinning broke something | `git checkout -- requirements.txt` — restore original |

---

### Exit Criteria — Phase 1A

All must be true before Phase 1B begins:

- [ ] `git log --oneline` shows exactly 1 commit
- [ ] `git tag -l` shows `v0.1.0-phase1-snapshot`
- [ ] `git ls-files | grep .venv` returns empty
- [ ] `grep ">=" requirements.txt` returns empty
- [ ] `python3 -c "from trading_system import TradingSystem"` succeeds
- [ ] `python3 backtest.py` completes without import errors

**Estimated effort:** 1–2 hours (mostly verification time)

---

---

## Phase 1B — Repository Cleanup

### Objective

Remove redundant files, migrate valuable documentation to `docs/`, and reduce the root directory from 30+ items to a clean, professional structure. No code is modified. No module logic is changed. This phase is purely organizational.

---

### Prerequisites

- [ ] Phase 1A exit criteria all met
- [ ] Git initialized and baseline snapshot committed
- [ ] `develop` branch is active (`git branch` shows `* develop`)

---

### Tasks

#### Task 1B-1: Create Cleanup Branch
**Duration:** 1 minute

```bash
git checkout develop
git checkout -b cleanup/phase0-file-removal
```

---

#### Task 1B-2: Migrate Valuable Root Docs to `docs/`
**Duration:** 10 minutes

These 4 files have content worth preserving. They must be moved **before** the root copies are deleted.

```bash
# Move files with git mv so history is tracked
git mv EXAMPLES.md docs/EXAMPLES.md
git mv RISK_GUARD.md docs/RISK_GUARD.md
git mv WALK_FORWARD.md docs/WALK_FORWARD.md
git mv SYSTEM_OVERVIEW.txt docs/SYSTEM_OVERVIEW.md

# Verify
ls docs/
# Should now show 12 files including the 4 just moved
```

**Why `git mv` not `mv`:** `git mv` preserves file history. `mv` + `git add` loses the history trail. In a financial audit context, traceability matters.

---

#### Task 1B-3: Merge Key Content from QUICKSTART and SETUP_GUIDE into README
**Duration:** 20 minutes

Before deleting `QUICKSTART.md` and `SETUP_GUIDE.md`, extract and add two sections to `README.md`:

- Troubleshooting section (from `QUICKSTART.md` — 5 specific error/fix pairs)
- Verify installation steps (from `SETUP_GUIDE.md`)

The new `README.md` already has the structure; this adds the troubleshooting content.

---

#### Task 1B-4: Delete Stale Documentation — Batch 1 (Zero-Value Files)
**Duration:** 3 minutes

These files contain no unique content and are pure administrative/delivery artifacts.

```bash
git rm CHECKLIST.md
git rm DELIVERY_SUMMARY.md
git rm IMPLEMENTATION_SUMMARY.md
git rm INDEX.md
git rm PROJECT_STRUCTURE.txt
git rm START_HERE.txt
git rm .DS_Store
```

---

#### Task 1B-5: Delete Documentation — Batch 2 (Content Already Migrated or Merged)
**Duration:** 3 minutes

Execute only after confirming Tasks 1B-2 and 1B-3 are complete.

```bash
# Root architecture doc superseded by docs/ARCHITECTURE.md
git rm ARCHITECTURE.md

# Commands already in README.md
git rm COMMANDS.txt

# Content merged into README.md in Task 1B-3
git rm QUICKSTART.md
git rm SETUP_GUIDE.md
```

---

#### Task 1B-6: Delete Root-Level Python Orphans
**Duration:** 2 minutes

These three files are confirmed duplicates with zero callers (validated by AST scan in VALIDATION_REPORT.md).

```bash
git rm data_fetch.py
git rm indicators.py
git rm structure.py
```

---

#### Task 1B-7: Commit the Cleanup
**Duration:** 3 minutes

```bash
git add -A
git commit -m "cleanup: remove duplicate files and consolidate documentation

Removed 3 root-level Python orphans (confirmed no callers via AST scan):
  - data_fetch.py (superseded by data/data_fetch.py)
  - indicators.py (superseded by indicators/indicators.py)
  - structure.py (superseded by indicators/momentum.py)

Removed 7 zero-value documentation artifacts:
  - CHECKLIST.md, DELIVERY_SUMMARY.md, IMPLEMENTATION_SUMMARY.md
  - INDEX.md, PROJECT_STRUCTURE.txt, START_HERE.txt, .DS_Store

Migrated 4 files with preserved content to docs/:
  - EXAMPLES.md → docs/EXAMPLES.md
  - RISK_GUARD.md → docs/RISK_GUARD.md
  - WALK_FORWARD.md → docs/WALK_FORWARD.md
  - SYSTEM_OVERVIEW.txt → docs/SYSTEM_OVERVIEW.md

Merged 2 files' key content into README.md then removed:
  - QUICKSTART.md, SETUP_GUIDE.md

Removed 3 redundant/superseded docs:
  - COMMANDS.txt (in README), ARCHITECTURE.md (superseded by docs/)

See docs/VALIDATION_REPORT.md for full pre-deletion analysis.
See docs/CLEANUP_PLAN.md for the plan this executes."
```

---

#### Task 1B-8: Merge Cleanup Branch to Develop
**Duration:** 3 minutes

```bash
git checkout develop
git merge --squash cleanup/phase0-file-removal
git commit -m "cleanup: Phase 1B complete — repository structure cleaned"
git branch -d cleanup/phase0-file-removal
```

---

### Deliverables — Phase 1B

| Deliverable | Description | Count |
|-------------|-------------|-------|
| Files deleted — Python orphans | `data_fetch.py`, `indicators.py`, `structure.py` | 3 |
| Files deleted — stale docs | `CHECKLIST.md`, `DELIVERY_SUMMARY.md`, `IMPLEMENTATION_SUMMARY.md`, `INDEX.md`, `PROJECT_STRUCTURE.txt`, `START_HERE.txt`, `.DS_Store` | 7 |
| Files deleted — merged/superseded docs | `ARCHITECTURE.md`, `COMMANDS.txt`, `QUICKSTART.md`, `SETUP_GUIDE.md` | 4 |
| Files migrated to `docs/` | `EXAMPLES.md`, `RISK_GUARD.md`, `WALK_FORWARD.md`, `SYSTEM_OVERVIEW.txt` | 4 |
| **Total files removed from root** | | **14** |
| Clean git commit on develop | 1 commit with full rationale | 1 |

---

### Validation Steps — Phase 1B

```bash
# V1: Python imports still work after orphan deletion
source .venv/bin/activate
python3 -c "from indicators import add_all_indicators; print('indicators OK')"
python3 -c "from data import fetch_gold_data; print('data OK')"
python3 -c "from trading_system import TradingSystem; print('trading_system OK')"

# V2: All entry points still run
python3 -c "
import sys
sys.path.insert(0, '.')
from trading_system import TradingSystem
from backtesting import BacktestEngine
from validation.walk_forward import WalkForwardEvaluator
print('All imports OK')
"

# V3: Root directory is clean (≤ 15 items)
ls /Users/naveengunapaneni/Desktop/xauusd_phase1/ | grep -v ".venv\|__pycache__" | wc -l
# Expected: ≤ 15

# V4: docs/ has all expected files
ls docs/ | wc -l
# Expected: 12 files (8 original + 4 migrated)

# V5: No unique functions lost
python3 -c "
from data import fetch_gold_data, fetch_multiple_timeframes, resample_data
from indicators import add_all_indicators, add_structure_levels, ema, rsi, atr
print('All functions accessible')
"

# V6: Git history preserved
git log --oneline
# Expected: 2 commits (snapshot + cleanup)
```

---

### Rollback Steps — Phase 1B

| Scenario | Action |
|----------|--------|
| Something broke after deletion | `git checkout v0.1.0-phase1-snapshot -- <filename>` |
| Need to recover any deleted file | `git show v0.1.0-phase1-snapshot:<path> > recovered_file` |
| Cleanup branch not yet merged, abandon it | `git checkout develop && git branch -D cleanup/phase0-file-removal` |
| Already merged, need to undo | `git revert HEAD` on develop |

---

### Exit Criteria — Phase 1B

All must be true before Phase 1C begins:

- [ ] `python3 -c "from trading_system import TradingSystem"` succeeds
- [ ] `python3 backtest.py` runs to completion without error
- [ ] `python3 walk_forward.py` runs to completion without error
- [ ] `python3 validation.py` runs to completion without error
- [ ] `ls | wc -l` at project root shows ≤ 15 items
- [ ] `ls docs/ | wc -l` shows ≥ 12 files
- [ ] `git log --oneline` shows clean history
- [ ] No `data_fetch.py`, `indicators.py`, `structure.py` at root

**Estimated effort:** 1–2 hours (mostly verification)

---

---

## Phase 1C — Critical Bug Fixes

### Objective

Fix the four correctness bugs identified as P0 in `docs/DEBT_PRIORITY.md`. These are not refactoring tasks — they are silent failures in the current system. Two of them mean the risk management system does not work as intended. All four must be fixed before any new feature development begins. Combined estimated fix time: under 2 hours.

---

### Prerequisites

- [ ] Phase 1B exit criteria all met
- [ ] Clean `develop` branch with cleanup commit
- [ ] All four entry points (`main.py`, `backtest.py`, `validation.py`, `walk_forward.py`) run without error

---

### Tasks

#### Task 1C-1: Create Bug Fix Branch
**Duration:** 1 minute

```bash
git checkout develop
git checkout -b fix/1c-critical-bug-fixes
```

---

#### Task 1C-2: Fix TD-11 — Wire `update_balance()` in Live Trading Loop
**File:** `trading_system.py`  
**Duration:** 15 minutes  
**Severity:** P0 — drawdown protection is completely inactive without this

**Root cause:** `TradingSystem.__init__` creates a `RiskManager` instance but `update_balance()` is never called. `peak_balance` stays at `0.0`. Every call to `_calculate_drawdown()` returns `0.0`. The `max_drawdown_percent` guard never fires.

**Exact fix locations in `trading_system.py`:**

1. At the start of `run_once()` — update balance before any checks:
```python
# ADD after: df = self.fetch_market_data(period="7d")
self.risk_manager.update_balance(self.broker.get_balance())
```

2. In `monitor_trade()` after a trade closes — update balance with realized PnL:
```python
# ADD after: self.risk_guard.record_trade(order.pnl, df.index[-1])
self.risk_manager.update_balance(self.broker.get_balance())
```

3. In `__init__()` — initialize peak_balance with starting balance:
```python
# ADD after: self.broker = PaperBroker(self.execution_config.account_balance)
self.risk_manager.update_balance(self.execution_config.account_balance)
```

**Verification:** After fix, run a cycle where the broker balance drops. Confirm `risk_manager.get_risk_metrics().current_drawdown_percent` returns a non-zero value proportional to the balance drop.

---

#### Task 1C-3: Fix TD-06 — Correct `get_equity()` in PaperBroker
**File:** `execution/paper_broker.py`  
**Duration:** 30 minutes  
**Severity:** P0 — unrealized PnL always reports zero

**Root cause:** The unrealized PnL loop uses `order.entry_price - order.entry_price` which is always zero. The method has no way to know the current market price.

**Exact fix:**

The method signature needs a `current_price` parameter. Since open positions may be across different symbols (Phase 2), the cleanest fix passes a price dict:

```python
def get_equity(self, current_prices: dict = None) -> float:
    """
    Get current equity (balance + unrealized PnL).

    Args:
        current_prices: Dict of {symbol: current_price} for open positions.
                        If None, returns balance only (conservative).

    Returns:
        Current equity value.
    """
    if current_prices is None:
        return self.balance

    unrealized_pnl = 0.0
    for order in self.order_manager.get_open_orders():
        price = current_prices.get(order.symbol)
        if price is None:
            continue
        if order.direction == "BUY":
            unrealized_pnl += (price - order.entry_price) * order.position_size
        else:  # SELL
            unrealized_pnl += (order.entry_price - price) * order.position_size

    return self.balance + unrealized_pnl
```

Update the call site in `trading_system.py` where equity is needed:
```python
# When monitoring a trade, pass current price
equity = self.broker.get_equity({self.execution_config.symbol: current_price})
```

**Verification:** Open a simulated BUY position at $2000. Call `get_equity({"XAUUSD": 2010})`. Confirm result = `balance + (2010 - 2000) * position_size`.

---

#### Task 1C-4: Fix TD-14 — Move Late Import to Module Top-Level
**File:** `strategy/signal_generator.py`  
**Duration:** 5 minutes  
**Severity:** P1 — hides dependency, breaks mocking in tests

**Root cause:** `from indicators.momentum import calculate_directional_confluence_score` is on line ~116 inside `generate_signal()` method body.

**Exact fix:** Move the import to the top of `strategy/signal_generator.py`, alongside the other imports:

```python
# Add to existing imports at top of file (after line 9)
from indicators.momentum import calculate_directional_confluence_score
```

Then remove the duplicate import from inside `generate_signal()`.

**Verification:** `python3 -c "from strategy import SignalGenerator"` should succeed. Running `ruff check strategy/signal_generator.py` should show no "import not at top of file" warning.

---

#### Task 1C-5: Fix TD-12 — Pass `WalkForwardConfig` Explicitly to `_run_segment`
**File:** `validation/walk_forward/evaluator.py`  
**Duration:** 30 minutes  
**Severity:** P1 — makes WalkForwardEvaluator untestable in isolation

**Root cause:** `_run_segment` accesses `self.current_config` which is set by `run()` at call time. Direct calls to `_run_segment` in tests will raise `AttributeError`.

**Exact fix:** Add `config: WalkForwardConfig` as a parameter to `_run_segment` and remove the reliance on `self.current_config`:

```python
def _run_segment(
    self,
    window_id: int,
    segment: str,
    df: pd.DataFrame,
    output_dir: Path,
    config: WalkForwardConfig,      # ADD THIS PARAMETER
) -> tuple:
    log_dir = output_dir / f"window_{window_id:03d}_{segment}"
    engine = BacktestEngine(self._engine_config(), log_dir=str(log_dir))
    result = normalize_result(engine.run(df, auto_approve=True))
    ...
    if segment == "test":
        result["status"] = evaluate_window_status(
            result,
            min_trades=config.min_trades_per_test,   # USE PARAMETER, not self.current_config
        )
```

Update all three call sites inside `run()`:
```python
train_result, train_regimes = self._run_segment(
    window.window_id, "train", window.train_df, output_dir, config
)
test_result, test_regimes = self._run_segment(
    window.window_id, "test", window.test_df, output_dir, config
)
```

Remove `self.current_config = config` line from `run()` — it is no longer needed.

**Verification:** `python3 walk_forward.py` must produce identical output to before the fix. The functional behavior does not change — only the parameter passing mechanism.

---

#### Task 1C-6: Commit Bug Fixes
**Duration:** 3 minutes

```bash
git add trading_system.py execution/paper_broker.py strategy/signal_generator.py validation/walk_forward/evaluator.py

git commit -m "fix: resolve 4 critical and high severity bugs (TD-06, TD-11, TD-12, TD-14)

TD-11: Wire RiskManager.update_balance() in TradingSystem.run_once()
  Peak balance was never updated, causing drawdown protection to be
  permanently inactive. Fixes silent safety failure.

TD-06: Fix PaperBroker.get_equity() unrealized PnL calculation
  Both operands were entry_price, making unrealized PnL always 0.
  Now accepts current_prices dict and computes correctly.

TD-14: Move late import to module top-level in signal_generator.py
  from indicators.momentum import calculate_directional_confluence_score
  was inside generate_signal() method body. Moved to module top.

TD-12: Pass WalkForwardConfig explicitly to _run_segment()
  Removes fragile self.current_config dependency, enables unit testing.

Fixes TD-06, TD-11, TD-12, TD-14"
```

---

#### Task 1C-7: Run Full System Verification
**Duration:** 20 minutes

```bash
source .venv/bin/activate

# Test 1: Import chain clean
python3 -c "
from trading_system import TradingSystem
from backtesting import BacktestEngine
from validation.walk_forward import WalkForwardEvaluator
from strategy import SignalGenerator
print('All imports OK')
"

# Test 2: Walk-forward runs and produces same results
python3 walk_forward.py
# Compare SYSTEM_EVALUATION.csv with pre-fix run

# Test 3: Backtest runs cleanly
python3 backtest.py

# Test 4: Validation runs cleanly
python3 validation.py

# Test 5: Manually verify TD-11 fix
python3 -c "
from config import RISK_CONFIG, EXECUTION_CONFIG
from risk import RiskManager
from execution import PaperBroker

broker = PaperBroker(10000.0)
rm = RiskManager(RISK_CONFIG)
rm.update_balance(broker.get_balance())
print('peak_balance:', rm.peak_balance)  # Must be 10000.0, not 0.0

# Simulate a 15% loss
rm.update_balance(8500.0)
metrics = rm.get_risk_metrics()
print('drawdown:', metrics.current_drawdown_percent)  # Must be ~15.0%, not 0%
print('can_trade:', metrics.can_trade)               # Must be False (>10% DD)
print('TD-11 fix verified:', not metrics.can_trade)
"

# Test 6: Manually verify TD-06 fix
python3 -c "
from execution import PaperBroker
broker = PaperBroker(10000.0)
order = broker.place_order('XAUUSD', 'BUY', 2000.0, 1990.0, 2020.0, 1.0)
equity = broker.get_equity({'XAUUSD': 2010.0})
balance = broker.get_balance()
unrealized = equity - balance
print('Entry price: 2000.0')
print('Current price: 2010.0')
print('Position size: 1.0')
print('Expected unrealized PnL: 10.0')
print('Actual unrealized PnL:', unrealized)  # Must be ~10.0, not 0.0
print('TD-06 fix verified:', abs(unrealized - 10.0) < 0.01)
"
```

---

#### Task 1C-8: Merge to Develop and Tag
**Duration:** 5 minutes

```bash
git checkout develop
git merge --no-ff fix/1c-critical-bug-fixes -m "fix: Phase 1C critical bug fixes complete"
git branch -d fix/1c-critical-bug-fixes

# Tag the clean state
git tag -a v0.1.0 -m "release: v0.1.0 — Phase 0 complete

Repository safety established, cleanup complete, critical bugs fixed.

Changes from v0.1.0-phase1-snapshot:
- Repository: git initialized, .gitignore, .env.example
- Governance: CONTRIBUTING.md, CHANGELOG.md, RELEASE_PROCESS.md,
              DEVELOPMENT_WORKFLOW.md, PROJECT_GOVERNANCE.md
- Documentation: Consolidated from 17 files to 1 README + 12 docs/
- Infrastructure: Pinned requirements.txt, requirements-dev.txt, pyproject.toml
- Cleanup: Removed 14 redundant root files, migrated 4 to docs/
- Bug fixes: TD-06, TD-11, TD-12, TD-14 resolved

Next milestone: v0.2.0 — Phase 1 Foundation Refactor (src/ migration)"
```

---

### Deliverables — Phase 1C

| Deliverable | File Changed | TD Resolved |
|-------------|-------------|-------------|
| `update_balance()` wired in live loop | `trading_system.py` | TD-11 |
| `get_equity()` correct formula | `execution/paper_broker.py` | TD-06 |
| Late import moved to top | `strategy/signal_generator.py` | TD-14 |
| `_run_segment` explicit config param | `validation/walk_forward/evaluator.py` | TD-12 |
| Git commit with all fixes | `fix/1c-critical-bug-fixes` merged to develop | — |
| `v0.1.0` release tag | Tagged on develop | — |

---

### Validation Steps — Phase 1C

```bash
# V1: TD-11 verified — drawdown protection active
python3 -c "
from config import RISK_CONFIG
from risk import RiskManager
rm = RiskManager(RISK_CONFIG)
rm.update_balance(10000.0)
rm.update_balance(8900.0)  # 11% drawdown
m = rm.get_risk_metrics()
assert not m.can_trade, 'Drawdown protection should block trading'
assert abs(m.current_drawdown_percent - 11.0) < 0.5, 'Drawdown % incorrect'
print('TD-11 PASS')
"

# V2: TD-06 verified — equity tracking correct
python3 -c "
from execution import PaperBroker
b = PaperBroker(10000.0)
b.place_order('XAUUSD','BUY',2000.0,1990.0,2020.0,1.0)
e = b.get_equity({'XAUUSD': 2005.0})
assert abs(e - (b.get_balance() + 5.0)) < 0.01, 'Equity incorrect'
print('TD-06 PASS')
"

# V3: TD-14 verified — import at top
python3 -c "
import ast
src = open('strategy/signal_generator.py').read()
tree = ast.parse(src)
for node in tree.body:
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        if hasattr(node, 'names'):
            for alias in (node.names if isinstance(node, ast.Import) else []):
                if 'confluence' in alias.name: print('TD-14 PASS')
        if isinstance(node, ast.ImportFrom) and node.module and 'momentum' in node.module:
            print('TD-14 PASS')
"

# V4: TD-12 verified — _run_segment takes config param
python3 -c "
import inspect
from validation.walk_forward.evaluator import WalkForwardEvaluator
sig = inspect.signature(WalkForwardEvaluator._run_segment)
assert 'config' in sig.parameters, '_run_segment must accept config parameter'
print('TD-12 PASS')
"

# V5: Full system regression — backtest results unchanged
python3 backtest.py 2>&1 | tail -20

# V6: Walk-forward regression — stability score same order of magnitude
python3 walk_forward.py 2>&1 | grep -E "Consistency|Status|Windows"
```

---

### Rollback Steps — Phase 1C

| Scenario | Action |
|----------|--------|
| Bug fix broke a test or runtime | `git checkout develop -- <filename>` (restore pre-fix version) |
| All four fixes need reverting | `git revert HEAD` on fix branch before merging |
| Already merged, need to undo | `git revert <merge-commit-hash>` on develop |
| Recovery to pre-cleanup state | `git checkout v0.1.0-phase1-snapshot` |

---

### Exit Criteria — Phase 1C

All must be true before Phase 1 Foundation Refactor begins:

- [ ] TD-11: `rm.get_risk_metrics().can_trade == False` after simulated >10% drawdown
- [ ] TD-06: `broker.get_equity({"XAUUSD": price})` returns non-zero unrealized PnL
- [ ] TD-14: `grep "from indicators.momentum" strategy/signal_generator.py` appears in top imports only
- [ ] TD-12: `inspect.signature(WalkForwardEvaluator._run_segment)` shows `config` parameter
- [ ] `python3 backtest.py` produces results within 5% of pre-fix run (identical logic, different format)
- [ ] `python3 walk_forward.py` produces valid output
- [ ] `git log --oneline` shows clean commit history
- [ ] `git tag -l` shows both `v0.1.0-phase1-snapshot` and `v0.1.0`

**Estimated effort:** 1.5–2 hours (fixes are small; most time is verification)

---

## Summary: All Three Phases

| Phase | Goal | Duration | Files Changed | TD Items |
|-------|------|----------|--------------|----------|
| 1A — Repository Safety | Git + infrastructure | 1–2 hrs | `.gitignore` ✅, `.env.example` ✅, `requirements.txt`, `requirements-dev.txt`, `pyproject.toml` | TD-16 ✅, TD-17, TD-05 (partial) |
| 1B — Cleanup | Remove 14 files, migrate 4 | 1–2 hrs | 14 deleted, 4 moved | None (organizational only) |
| 1C — Bug Fixes | Fix 4 correctness bugs | 1.5–2 hrs | `trading_system.py`, `paper_broker.py`, `signal_generator.py`, `evaluator.py` | TD-06, TD-11, TD-12, TD-14 |
| **Total** | | **4–6 hours** | **~20 file operations** | **6 TD items resolved** |

### Release Tag Progression

```
v0.1.0-phase1-snapshot   ← Created in Phase 1A (rollback point)
        │
        ▼
v0.1.0                   ← Created in Phase 1C (clean baseline)
        │
        ▼
v0.2.0                   ← Created after Phase 1 Foundation Refactor
```

---

*End of Execution Plan*  
*Status: AWAITING APPROVAL — no actions taken*  
*Last updated: 2026-06-04*
