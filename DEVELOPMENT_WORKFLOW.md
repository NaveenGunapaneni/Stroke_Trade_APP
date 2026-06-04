# Development Workflow

The day-to-day working process for all contributors on AlgoEdge.

---

## Daily Development Cycle

```
1. Pull latest develop
2. Create feature/fix branch
3. Write code + tests
4. Run checks locally
5. Commit (Conventional Commits format)
6. Push and open PR
7. Pass review + CI
8. Merge to develop
```

---

## Environment Setup (First Time)

```bash
# Navigate to project
cd /path/to/algoedge

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate   # macOS/Linux
# .venv\Scripts\activate    # Windows

# Install all dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Set up environment variables
cp .env.example .env
# Open .env and fill in your values (Telegram token, etc.)

# Verify setup
python3 -c "import pandas, numpy, yfinance; print('Dependencies OK')"
python3 backtest.py
```

---

## Starting a New Piece of Work

```bash
# Always start from latest develop
git checkout develop
git pull origin develop

# Create your branch
# Pattern: type/ticket-slug
git checkout -b feature/42-telegram-notifier
git checkout -b fix/11-update-balance
git checkout -b cleanup/phase0-file-removal
git checkout -b docs/contributing-guide
```

---

## Local Quality Checks (Run Before Every Commit)

```bash
# Activate environment first
source .venv/bin/activate

# Format code
black src/ cli/ tests/

# Lint
ruff check src/ cli/ tests/

# Type check
mypy src/

# Run tests
pytest tests/ --cov=src --cov-report=term-missing

# Quick sanity check — all entry points load cleanly
python3 -c "from trading_system import TradingSystem; print('OK')"
python3 -c "from backtesting import BacktestEngine; print('OK')"
```

### One-Line Pre-Commit Check

```bash
black . && ruff check . && pytest tests/ -q
```

---

## Writing Tests

Tests live in `tests/` mirroring the `src/` structure.

```
src/risk/position_sizing.py   →   tests/unit/test_position_sizing.py
src/data/providers/coindcx.py →   tests/unit/test_coindcx_provider.py
src/engine/backtest_mode.py   →   tests/integration/test_backtest_engine.py
```

### Test File Template

```python
"""Tests for src/module/file.py"""
import pytest
from src.module.file import MyClass


class TestMyClass:
    """Tests for MyClass."""

    def test_happy_path(self):
        """Describe what this tests."""
        # Arrange
        obj = MyClass(param=value)
        
        # Act
        result = obj.method()
        
        # Assert
        assert result == expected

    def test_edge_case(self):
        """Edge case: describe the scenario."""
        ...

    def test_error_condition(self):
        """Should raise ValueError when input is invalid."""
        with pytest.raises(ValueError):
            MyClass(param=invalid_value)
```

### Using Fixtures (conftest.py)

```python
# tests/conftest.py provides:
# - sample_ohlcv_df: 200-bar synthetic OHLCV DataFrame
# - strategy_config: default StrategyConfig
# - risk_config: default RiskConfig
# - paper_broker: PaperBroker with $10,000 balance

def test_signal_generator(sample_ohlcv_df, strategy_config):
    from src.strategy.strategies.ema_bos_pullback import EmaBOSPullbackStrategy
    strategy = EmaBOSPullbackStrategy(strategy_config)
    df = strategy.prepare(sample_ohlcv_df)
    signal = strategy.generate_signal(df)
    # assert ...
```

---

## Committing

```bash
# Stage specific files (never git add . blindly)
git add src/risk/trade_risk.py tests/unit/test_trade_risk.py

# Verify what you're staging
git diff --staged

# Commit with Conventional Commit format
git commit -m "fix(risk): wire update_balance() call in trading cycle

RiskManager.update_balance() was never called in TradingSystem.run_once(),
causing drawdown protection to be silently inactive.

Fixes TD-11"

# Push to remote
git push origin fix/11-update-balance
```

---

## Opening a Pull Request

1. Push your branch: `git push origin <branch-name>`
2. Open PR from your branch → `develop` (or `main` for hotfixes)
3. Fill in the PR template (see `CONTRIBUTING.md`)
4. Assign a reviewer
5. Wait for CI to pass
6. Address review comments with new commits (don't force-push)
7. Reviewer approves → merge

---

## Running the System Locally

### Paper Trading (Interactive)

```bash
source .venv/bin/activate
python3 main.py
# Respond: A=approve, R=reject, M=modify, Q=quit
```

### Historical Backtest

```bash
python3 backtest.py
# Results saved to logs/backtest/
```

### In/Out-of-Sample Validation

```bash
python3 validation.py
# Results saved to logs/validation/
```

### Walk-Forward Validation

```bash
# Default (60d data, 30d train, 10d test)
python3 walk_forward.py

# Custom windows
python3 walk_forward.py --train-days 45 --test-days 15 --step-days 15

# With more data
python3 walk_forward.py --period 60d --train-days 30 --test-days 10
```

---

## Reviewing Results

```bash
# Quick summary
cat logs/backtest/validation_report.csv

# Walk-forward decision
cat logs/walk_forward/SYSTEM_EVALUATION.csv

# Trade log
cat logs/trades.csv | column -t -s,
```

---

## Working with Configuration

All configuration lives in `config/settings.py`. For local experiments, override via environment variables in `.env` rather than changing the source file.

```bash
# .env override example
RISK_PER_TRADE=0.01         # Use 1% risk for testing
MAX_TRADES_PER_DAY=2        # Limit trades during testing
```

Never commit changed default values in `config/settings.py` without a PR and discussion.

---

## Working with Data Cache

Downloaded market data is cached in `data_cache/` (gitignored). If you need fresh data:

```bash
# Delete cache to force fresh fetch
rm data_cache/*.csv

# Or fetch with a different period
# (cache is keyed by symbol + interval + period)
```

---

## Debugging Tips

```bash
# Check which module Python is actually importing
python3 -c "import indicators; print(indicators.__file__)"

# Check what a config looks like at runtime
python3 -c "from config import STRATEGY_CONFIG; print(STRATEGY_CONFIG)"

# Run a single test with verbose output
pytest tests/unit/test_position_sizing.py -v

# Run tests matching a keyword
pytest tests/ -k "risk_guard" -v
```

---

## Handling Secrets in Development

```bash
# Load .env automatically (when python-dotenv is installed)
# All code should use: os.getenv("TELEGRAM_BOT_TOKEN")
# Never: from config import TELEGRAM_TOKEN  (if token is hardcoded)

# Check nothing sensitive is tracked
git status
git diff --staged | grep -E "token|secret|key|password"
```

If you accidentally commit a secret:
1. Immediately rotate the compromised credential
2. Use `git filter-branch` or BFG Repo Cleaner to remove from history
3. Force push (requires team coordination)
4. Notify the team

---

## Getting Help

- Check `docs/` for architecture and design decisions
- Check `docs/TECHNICAL_DEBT.md` for known issues before creating a new one
- Check `CHANGELOG.md` for recent changes
- If something is broken, check TD-06 and TD-11 first — they are known silent failures

---

*Last updated: 2026-06-04*
