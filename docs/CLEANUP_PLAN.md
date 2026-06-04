# Repository Cleanup Plan
**Project:** xauusd_phase1 → AlgoEdge  
**Date:** 2026-06-03  
**Status:** Awaiting Approval Before Execution

---

## Overview

This plan has three stages:

1. **Immediate deletions** — files that are duplicates or have zero forward value (safe to delete now)
2. **Documentation consolidation** — merge overlapping docs into a clean minimal set
3. **Structural migration** — reorganize code into the new `src/` layout (done during Phase 2 dev)

Stages 1 and 2 can be executed immediately. Stage 3 happens alongside development work.

---

## Stage 1: Immediate File Deletions

### 1.1 Root-Level Python Duplicates

These three files contain code that is a subset of what already exists in the package modules. They serve no purpose and create confusion about which is authoritative.

```bash
# Confirm content is in package (already verified in audit)
# data/data_fetch.py contains all logic from data_fetch.py
# indicators/indicators.py contains all logic from indicators.py
# indicators/momentum.py + strategy/signal_generator.py covers structure.py

rm data_fetch.py
rm indicators.py
rm structure.py
```

**Risk:** None. These are not imported by any module package. Imports in `main.py`, `trading_system.py`, `backtest.py`, `walk_forward.py`, `validation.py` all use the package versions.

**Verification:** Run `grep -r "from data_fetch import\|import data_fetch" .` — only returns root-level scripts (none of which will be kept long-term). Same for `import indicators` at root level.

---

### 1.2 Stale Documentation Files

These files are internal delivery/project-management artifacts from the Phase 1 build. They contain no architectural decisions or technical content not already covered by the remaining documentation.

```bash
rm CHECKLIST.md           # Phase 1 completion checklist — irrelevant going forward
rm DELIVERY_SUMMARY.md    # Delivery invoice from prior work session
rm IMPLEMENTATION_SUMMARY.md  # Phase 1 summary — superseded by this audit
rm INDEX.md               # File index — auto-inferable from project structure
rm PROJECT_STRUCTURE.txt  # Directory tree snapshot — outdated and redundant
rm START_HERE.txt         # Copy-paste setup guide — merging into README
rm SYSTEM_OVERVIEW.txt    # ASCII diagrams — merging into ARCHITECTURE.md
```

**Risk:** None. Pure documentation with no code dependency.

---

### 1.3 OS Artifacts

```bash
rm .DS_Store
```

---

## Stage 2: Documentation Consolidation

The target state is **one README** and a **`docs/` folder** with purpose-specific documents. No more 13 scattered .md and .txt files at the root.

### 2.1 Files to Consolidate Into a New Root `README.md`

Source content from:
- `QUICKSTART.md` → Section: Quick Start
- `SETUP_GUIDE.md` → Section: Installation
- `COMMANDS.txt` → Section: Common Commands

The new `README.md` covers: project overview, installation, quick start, configuration, run commands, and a link to `docs/` for deep-dive documentation.

**After consolidation, delete:**
```bash
rm QUICKSTART.md
rm SETUP_GUIDE.md
rm COMMANDS.txt
```

### 2.2 Files to Consolidate Into `docs/ARCHITECTURE.md`

The new `docs/ARCHITECTURE.md` (already written) supersedes:
```bash
rm ARCHITECTURE.md    # root-level — replaced by docs/ARCHITECTURE.md
```

### 2.3 Files to Migrate as-is into `docs/`

```bash
mv RISK_GUARD.md docs/RISK_GUARD.md
mv WALK_FORWARD.md docs/WALK_FORWARD.md
mv EXAMPLES.md docs/EXAMPLES.md
```

### 2.4 Root README

Delete old `README.md` after new one is written:
```bash
# After writing new consolidated README.md:
# The new file replaces the old one in-place (no separate delete needed)
```

---

## Stage 3: Structural Migration (During Development)

This stage is executed as part of Phase 2 development work — not as a pre-cleanup step. Each module is migrated when its corresponding development task begins.

### Migration Order (aligns with development phases)

```
Step 1: Create new directory structure
  mkdir -p src/{config,data/providers,indicators,strategy/strategies,signals}
  mkdir -p src/{risk/guard,execution/brokers,portfolio,analytics/validation/walk_forward}
  mkdir -p src/{notifications,logging_,engine/run_modes}
  mkdir -p cli tests/{unit,integration} docs

Step 2: Add .gitignore, .env.example, pyproject.toml, requirements-dev.txt

Step 3: Migrate config/ → src/config/ (add multi-asset support)

Step 4: Migrate data/ → src/data/ (add DataSource ABC + CoinDCX provider)

Step 5: Migrate indicators/ → src/indicators/ (split by concern)

Step 6: Migrate strategy/ → src/strategy/ (add Strategy ABC)

Step 7: Migrate risk/ + risk_guard/ → src/risk/ (fix TD-11, add portfolio_risk)

Step 8: Migrate execution/ → src/execution/ (add Broker ABC, fix get_equity)

Step 9: Create src/portfolio/ (new)

Step 10: Migrate notifications/ → src/notifications/ (add Telegram)

Step 11: Migrate trade_logging/ → src/logging_/ (add SQLite)

Step 12: Migrate backtesting/ + validation/ → src/engine/ + src/analytics/

Step 13: Migrate entry-point scripts → cli/

Step 14: Write tests/ suite

Step 15: Delete old top-level packages (config/, data/, indicators/, etc.)
         once all imports are updated and tests pass
```

---

## Stage 4: Add Missing Infrastructure Files

These files don't exist yet and must be created:

### 4.1 `.gitignore`

```
.venv/
__pycache__/
*.pyc
.env
data_cache/
logs/
*.db
.DS_Store
.pytest_cache/
*.egg-info/
dist/
build/
```

### 4.2 `.env.example`

```
# Data Sources
COINDCX_API_KEY=your_key_here
COINDCX_SECRET=your_secret_here

# Notifications
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here

# Trading Mode
TRADING_MODE=paper   # paper | live

# Logging
LOG_LEVEL=INFO
LOG_DIR=logs/
```

### 4.3 `requirements.txt` (updated with pinned versions)

```
pandas==2.2.2
numpy==1.26.4
yfinance==0.2.54
python-telegram-bot==21.3
python-dotenv==1.0.1
requests==2.32.3
pytz==2024.1
```

### 4.4 `requirements-dev.txt`

```
pytest==8.2.2
pytest-cov==5.0.0
black==24.4.2
ruff==0.4.5
mypy==1.10.0
```

### 4.5 `pyproject.toml`

```toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.backends.legacy:build"

[project]
name = "algoedge"
version = "1.0.0"
python_requires = ">=3.10"

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--cov=src --cov-report=term-missing"

[tool.black]
line-length = 100

[tool.ruff]
line-length = 100

[tool.mypy]
python_version = "3.10"
ignore_missing_imports = true
```

---

## Cleanup Execution Checklist

### Stage 1 — Immediate Deletions (do now)
- [ ] `rm data_fetch.py`
- [ ] `rm indicators.py`
- [ ] `rm structure.py`
- [ ] `rm CHECKLIST.md`
- [ ] `rm DELIVERY_SUMMARY.md`
- [ ] `rm IMPLEMENTATION_SUMMARY.md`
- [ ] `rm INDEX.md`
- [ ] `rm PROJECT_STRUCTURE.txt`
- [ ] `rm START_HERE.txt`
- [ ] `rm SYSTEM_OVERVIEW.txt`
- [ ] `rm .DS_Store`

### Stage 2 — Documentation Consolidation (do now)
- [ ] Write new consolidated `README.md`
- [ ] `rm QUICKSTART.md` (after content merged)
- [ ] `rm SETUP_GUIDE.md` (after content merged)
- [ ] `rm COMMANDS.txt` (after content merged)
- [ ] `rm ARCHITECTURE.md` (root) — replaced by `docs/ARCHITECTURE.md`
- [ ] `mv RISK_GUARD.md docs/RISK_GUARD.md`
- [ ] `mv WALK_FORWARD.md docs/WALK_FORWARD.md`
- [ ] `mv EXAMPLES.md docs/EXAMPLES.md`

### Stage 3 — Infrastructure Files (do now)
- [ ] Create `.gitignore`
- [ ] Create `.env.example`
- [ ] Update `requirements.txt` with pinned versions
- [ ] Create `requirements-dev.txt`
- [ ] Create `pyproject.toml`

### Stage 4 — Structural Migration (during Phase 2 dev)
- [ ] Create `src/` directory structure
- [ ] Migrate modules one-by-one per roadmap order
- [ ] Update all imports
- [ ] Run tests after each migration
- [ ] Delete old top-level packages after full migration

---

## Impact Assessment

| Action | Files Affected | Breaking Risk | Reversible |
|--------|---------------|---------------|------------|
| Delete root .py duplicates | 3 files | None (not imported by packages) | Via git |
| Delete stale docs | 7 files | None | Via git |
| Consolidate remaining docs | 5 files | None | Via git |
| Add infrastructure files | 5 new files | None | Via git |
| Structural migration | All source files | High (must update all imports) | Via git branch |

**Recommendation:** Execute Stages 1–3 on `main` immediately. Create a `feature/platform-v2` branch for Stage 4.

---

*End of Cleanup Plan*
