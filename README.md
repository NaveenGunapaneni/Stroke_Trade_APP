# AlgoEdge Trading Platform

A professional, modular, multi-asset algorithmic trading platform. Built from the XAUUSD Phase 1 prototype, now being transformed into a full-scale systematic trading infrastructure.

**Current state:** Phase 1 — functional single-asset paper trading for XAUUSD (Gold Futures)  
**Target state:** Multi-asset live trading across XAUUSD, BTC, ETH, SOL, DOGE with Telegram notifications

---

## Documentation

All detailed documentation is in the `docs/` folder:

| Document | Description |
|----------|-------------|
| `docs/PRD.md` | Product Requirements Document |
| `docs/ARCHITECTURE.md` | Software Architecture Document |
| `docs/ROADMAP.md` | Development Roadmap & Phase Milestones |
| `docs/REPOSITORY_AUDIT.md` | Full codebase audit report |
| `docs/CLEANUP_PLAN.md` | Repository cleanup and migration plan |
| `docs/TECHNICAL_DEBT.md` | Technical debt register |
| `docs/RISK_GUARD.md` | Risk guard system documentation |
| `docs/WALK_FORWARD.md` | Walk-forward validation guide |

---

## Current Project Structure (Phase 1)

```
xauusd_phase1/
├── config/          # Centralized configuration (dataclasses)
├── data/            # Data fetching (Yahoo Finance, caching)
├── indicators/      # Technical indicators (EMA, ATR, RSI, MACD, confluence)
├── strategy/        # Signal generation (BOS + pullback)
├── risk/            # Position sizing, drawdown tracking
├── risk_guard/      # Pre-trade gatekeeping (regime, session, quality, cooldown)
├── execution/       # Order management, paper broker
├── notifications/   # CLI notifier, Notifier ABC
├── trade_logging/   # CSV trade and signal logging
├── backtesting/     # Historical backtest engine
├── validation/      # In/out-of-sample + walk-forward validation
├── docs/            # All project documentation
├── data_cache/      # Local OHLCV data cache (gitignored)
├── logs/            # Run output: trades, signals, reports (gitignored)
├── main.py          # Live/paper trading entry point
├── backtest.py      # Historical backtest entry point
├── validation.py    # In/out-of-sample validation entry point
├── walk_forward.py  # Walk-forward validation entry point
├── trading_system.py # Main orchestrator
└── requirements.txt
```

---

## Quick Start

### 1. Setup

```bash
cd /path/to/xauusd_phase1
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Run Paper Trading

```bash
source .venv/bin/activate
python3 main.py
```

Respond to signals with:
- `A` — Approve and execute
- `R` — Reject / skip
- `M` — Modify SL/TP
- `Q` — Quit

### 3. Run Historical Backtest

```bash
python3 backtest.py
```

### 4. Run Validation

```bash
# In/out-of-sample
python3 validation.py

# Walk-forward
python3 walk_forward.py
python3 walk_forward.py --train-days 30 --test-days 10 --step-days 10
```

---

## Configuration

All settings are in `config/settings.py`. Key parameters:

```python
# Strategy
StrategyConfig(
    ema_fast=20,                   # Fast EMA period
    ema_slow=50,                   # Slow EMA period
    min_confluence_score=0.60,     # Signal confidence threshold
    atr_multiplier_sl=1.5,         # Stop loss = ATR × 1.5
    atr_multiplier_tp=3.0,         # Take profit = ATR × 3.0
)

# Risk
RiskConfig(
    risk_per_trade=0.02,           # 2% account risk per trade
    max_trades_per_day=5,
    max_drawdown_percent=10.0,
    cooldown_minutes=30,
)

# Execution
ExecutionConfig(
    broker="paper",
    symbol="XAUUSD",
    timeframe="15m",
    account_balance=10000.0,
)
```

---

## Strategy Logic

Entry signals based on two conditions:

1. **Break of Structure (BOS)** — price closes above recent high (bullish) or below recent low (bearish), confirmed by trend direction
2. **Pullback Entry** — price retraces to EMA50 from the trend direction

Signal must pass confluence scoring (EMA alignment 30%, MACD 20%, RSI 20%, trend slope 20%, trend strength 10%) and the full risk guard suite before reaching the user.

---

## Risk Guard System

Pre-trade controls that gate every signal:

- **Daily loss lock** — stops trading if daily PnL loss exceeds threshold
- **Loss streak lock** — cooldown after N consecutive losses
- **Cooldown engine** — no trading after large single loss
- **Session filter** — London/NY session windows only, rollover hours blocked
- **Regime filter** — trending regime required (rejects ranging, high-volatility)
- **Signal quality scorer** — 0-100 score; below threshold = reject

---

## Development Status

See `docs/ROADMAP.md` for the full plan. Summary:

| Phase | Status | Target |
|-------|--------|--------|
| Phase 0: Cleanup & Infra | Planned | Week 1 |
| Phase 1: Foundation Refactor | Planned | Weeks 2-4 |
| Phase 2: Multi-Asset + Telegram | Planned | Weeks 5-8 |
| Phase 3: Live Trading | Planned | Weeks 9-12 |
| Phase 4: Analytics & Ops | Planned | Weeks 13-16 |

---

## Disclaimer

For educational and research purposes. Algorithmic trading carries significant financial risk. Always backtest thoroughly, paper trade before going live, and never risk capital you cannot afford to lose.
