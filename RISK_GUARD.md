# Risk Guard Layer

The `risk_guard/` package is a pre-trade supervisor. Strategy code may still
generate signals, but the guard decides whether a signal is trade-eligible.

## Folder Structure

```text
risk_guard/
  __init__.py
  cooldown.py
  daily_lock.py
  decision_engine.py
  regime_filter.py
  session_filter.py
  signal_quality.py
```

## Components

- `DailyLossLock`: blocks trading after max daily loss or max loss streak.
- `CooldownEngine`: enforces temporary no-trade windows after large losses.
- `SessionFilter`: allows only configured London/New York windows and blocks rollover/news windows.
- `RegimeFilter`: classifies market as `trending`, `ranging`, `high_volatility`, or `low_volatility`.
- `SignalQualityScorer`: scores signals from 0 to 100 using trend, confirmation, momentum, structure, and volatility.
- `DecisionEngine`: combines all checks and returns `APPROVED` or `REJECTED` with reasons.

## Configuration Example

```python
RISK_GUARD_CONFIG = RiskGuardConfig(
    max_daily_loss_pct=3.0,
    max_consecutive_losses=3,
    loss_streak_cooldown_minutes=180,
    allowed_sessions_utc=((7, 11), (12, 20)),
    rollover_hours_utc=(21, 22),
    min_signal_quality=75,
    allowed_regimes=("trending",),
    manual_news_windows_utc=(
        ("FOMC", "2026-05-06T17:30:00+00:00", "2026-05-06T18:30:00+00:00"),
    ),
)
```

## Integration Example

```python
from risk_guard import DecisionEngine

risk_guard = DecisionEngine(RISK_GUARD_CONFIG, starting_balance=10000)

decision = risk_guard.evaluate(
    signal=signal,
    df=prepared_market_data,
    current_balance=paper_broker.get_balance(),
    timestamp=signal.timestamp,
)

if not decision.approved:
    print(decision.format())
    return None
```

After a trade closes, feed the result back into the guard:

```python
risk_guard.record_trade(order.pnl, close_timestamp)
```

## Sample Rejected Trade Output

```text
TRADE REJECTED
Signal Quality: 65/100 (weak)
Market Regime: ranging
Reason:
- outside allowed London/NY sessions: 22:00 UTC
- market regime rejected: ranging
- atr_percentile=0.14
- trend_strength_atr=0.08
- compression_atr=1.42
- signal quality score 65 below required 75
- trend alignment: pass (25)
- HTF confirmation proxy: fail (15)
- momentum: pass (20)
- structure quality: pass (25)
- volatility quality: fail (15)
```

## Current Validation Decision

The latest guard-enabled validation result is:

```text
In-sample:      PASS
Out-of-sample:  FAIL_LOW_SAMPLE
Full sample:    PASS
```

Professional interpretation: this is still research-only until the
out-of-sample trade count grows enough to trust the statistics.
